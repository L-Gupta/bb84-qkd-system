"""
FastAPI routes for BB84 QKD API.

Provides REST endpoints for executing the BB84 protocol,
analyzing results, and accessing protocol information.
"""

from fastapi import APIRouter, HTTPException, status
from datetime import datetime, timezone
import time

from core import QISKIT_AVAILABLE, QiskitBB84Protocol, BB84Protocol
from core.finite_key import PHASE_ERROR_LIMIT
from utils.key_utils import bits_to_hex, bits_to_base64, validate_key_quality
from utils.statistics import (
    generate_statistics_summary,
    calculate_expected_qber_from_intercept,
    compare_protocol_runs
)
from .models import (
    ProtocolRequest,
    ProtocolResponse,
    KeyData,
    TransmissionStats,
    SecurityStats,
    InformationTheoryStats,
    PerformanceStats,
    EavesdropperStats,
    BatchProtocolRequest,
    BatchProtocolResponse,
    ProtocolInfoResponse,
    SecurityThresholdResponse,
    AnalyzeEavesdropperRequest,
    AnalyzeEavesdropperResponse
)

# Create router
router = APIRouter(prefix="/api", tags=["BB84 Protocol"])


@router.post(
    "/protocol/execute",
    response_model=ProtocolResponse,
    status_code=status.HTTP_200_OK,
    summary="Execute BB84 Protocol",
    description="Execute BB84 using available implementation (Qiskit or Python)"
)
async def execute_protocol(request: ProtocolRequest):
    """
    Execute BB84 protocol using available implementation.
    
    Prefers Qiskit if available, falls back to pure Python implementation.
    
    Returns complete protocol results including:
    - Final shared key
    - Transmission statistics
    - Security metrics (QBER)
    - Performance analysis
    """
    
    try:
        start_time = time.time()
        
        implementation = QiskitBB84Protocol if QISKIT_AVAILABLE else BB84Protocol
        protocol = implementation(**request.model_dump(exclude={
            "with_eavesdropper", "eavesdropper_intercept_rate",
        }))
        result = protocol.execute(request.with_eavesdropper, request.eavesdropper_intercept_rate)

        # Generate comprehensive statistics
        stats = generate_statistics_summary(
            transmitted=result.total_transmitted,
            sifted=result.total_sifted,
            final_key_length=result.final_key_length,
            errors=result.errors_found,
            checked=result.sample_size,
            eavesdropper_present=request.with_eavesdropper
        )
        
        accepted = result.accepted and bool(result.final_key)
        key = None
        if accepted:
            key = KeyData(
                binary="".join(str(bit) for bit in result.final_key),
                hex=bits_to_hex(result.final_key),
                base64=bits_to_base64(result.final_key),
                length=result.final_key_length,
                quality=validate_key_quality(result.final_key),
            )
        phase_bound = result.phase_error_upper
        information = stats["information_theory"]
        response = ProtocolResponse(
            success=accepted,
            key=key,
            transmission=TransmissionStats(**stats["transmission"]),
            security=SecurityStats(
                qber=None if result.error_rate is None else result.error_rate * 100,
                errors_found=result.errors_found,
                bits_checked=result.sample_size,
                accepted=accepted,
                is_secure=accepted,
                security_threshold=PHASE_ERROR_LIMIT * 100,
                eavesdropper_detected=False,
                rejection_reason=result.rejection_reason,
                phase_error_upper=None if phase_bound is None else phase_bound * 100,
                z_key_bits=result.z_key_bits,
                extractable_bits=result.extractable_bits,
                reconciliation_leakage=result.reconciliation_leakage,
                verification_bits=result.verification_bits,
                parameter_failure=protocol.parameter_failure,
                verification_failure=protocol.verification_failure,
                privacy_failure=protocol.privacy_failure,
            ),
            information_theory=InformationTheoryStats(
                mutual_information=information["mutual_information"] if result.sample_size else None,
                secure_key_rate=stats["transmission"]["key_generation_rate"],
                expected_final_bits=result.extractable_bits,
            ),
            performance=PerformanceStats(**stats["performance"]),
            eavesdropper=EavesdropperStats(**result.eavesdropper_stats) if result.eavesdropper_stats else None,
            execution_time_ms=(time.time() - start_time) * 1000,
            timestamp=datetime.now(timezone.utc),
            protocol_version=f"BB84-{result.implementation}"
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Protocol execution failed: {str(e)}"
        )


@router.post(
    "/protocol/batch",
    response_model=BatchProtocolResponse,
    status_code=status.HTTP_200_OK,
    summary="Execute Multiple Protocol Runs",
    description="Execute BB84 protocol multiple times and aggregate results"
)
async def execute_batch_protocol(request: BatchProtocolRequest):
    """
    Execute BB84 protocol multiple times with same configuration.
    
    Useful for:
    - Statistical analysis
    - Testing protocol stability
    - Comparing different scenarios
    """
    try:
        start_time = time.time()
        
        results = []
        successful = 0
        failed = 0
        
        # Execute multiple runs
        for _ in range(request.runs):
            try:
                run_result = await execute_protocol(request.config)
                results.append(run_result)
                successful += int(run_result.success)
                failed += int(not run_result.success)
            except Exception:
                failed += 1
        
        # Generate aggregate statistics
        if results:
            stats_list = [
                {
                    "transmission": r.transmission.model_dump(),
                    "security": r.security.model_dump(),
                    "performance": r.performance.model_dump()
                }
                for r in results
            ]
            summary = compare_protocol_runs(stats_list)
        else:
            summary = {}
        
        total_time = (time.time() - start_time) * 1000
        
        return BatchProtocolResponse(
            total_runs=request.runs,
            successful_runs=successful,
            failed_runs=failed,
            results=results,
            summary=summary,
            execution_time_ms=total_time
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch execution failed: {str(e)}"
        )


@router.get(
    "/protocol/info",
    response_model=ProtocolInfoResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Protocol Information",
    description="Get information about the BB84 protocol"
)
async def get_protocol_info():
    """
    Get information about BB84 protocol.
    
    Returns:
    - Protocol name and description
    - Available features
    - Configurable parameters
    - Security threshold
    """
    return ProtocolInfoResponse()


@router.get(
    "/security/threshold",
    response_model=SecurityThresholdResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Security Threshold Information",
    description="Get information about QBER security threshold"
)
async def get_security_threshold():
    """
    Get security threshold information.
    
    Returns:
    - QBER threshold (11%)
    - Explanation
    - Example intercept rates and expected QBERs
    """
    return SecurityThresholdResponse()


@router.post(
    "/analyze/eavesdropper",
    response_model=AnalyzeEavesdropperResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Eavesdropper Impact",
    description="Analyze how different eavesdropper intercept rates affect QBER"
)
async def analyze_eavesdropper(request: AnalyzeEavesdropperRequest):
    """
    Analyze eavesdropper impact across different intercept rates.
    
    Returns:
    - Expected QBER for each intercept rate
    - Security status
    - Detection threshold
    """
    try:
        analysis = []
        
        for rate in request.intercept_rates:
            expected_qber = calculate_expected_qber_from_intercept(rate)
            within_limit = expected_qber <= PHASE_ERROR_LIMIT
            
            analysis.append({
                "intercept_rate": round(rate * 100, 1),
                "expected_qber": round(expected_qber * 100, 2),
                "mean_within_policy_limit": within_limit,
                "status": "Mean within policy limit" if within_limit else "Mean above policy limit"
            })
        
        # Find detection threshold (where QBER exceeds 11%)
        # Theoretical: 0.11 = rate * 0.25 => rate = 0.44
        detection_threshold = 0.44
        
        summary = (
            f"Analyzed {len(request.intercept_rates)} intercept rates. "
            f"The noiseless expected QBER crosses 11% above an intercept rate of {detection_threshold*100:.0f}%."
        )
        
        return AnalyzeEavesdropperResponse(
            analysis=analysis,
            detection_threshold=detection_threshold,
            summary=summary
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Check if API is running"
)
async def health_check():
    """Simple health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc),
        "version": "1.0.0",
        "qiskit_available": QISKIT_AVAILABLE
    }