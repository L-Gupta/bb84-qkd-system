"""
Pydantic models for BB84 API requests and responses.

Defines data schemas for API endpoints with validation.
"""

from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List, Dict
from datetime import datetime

from core.finite_key import (
    DEFAULT_PARAMETER_FAILURE,
    DEFAULT_PRIVACY_FAILURE,
    DEFAULT_VERIFICATION_FAILURE,
    PHASE_ERROR_LIMIT,
)


class ProtocolRequest(BaseModel):
    """
    Request model for executing BB84 protocol.
    """
    key_length: int = Field(
        default=256,
        ge=64,
        le=1024,
        description="Desired final key length in bits (64-1024)"
    )
    
    with_eavesdropper: bool = Field(
        default=False,
        description="Whether to simulate an eavesdropper"
    )
    
    eavesdropper_intercept_rate: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Fraction of qubits Eve intercepts (0.0-1.0)"
    )
    
    transmission_multiplier: int = Field(
        default=32,
        ge=2,
        le=256,
        description="Transmissions per requested bit"
    )
    
    basis_z_probability: float = Field(default=0.5, gt=0, lt=1)
    channel_error_rate: float = Field(default=0, ge=0, le=0.5)
    loss_rate: float = Field(default=0, ge=0, le=1)
    parameter_failure: float = Field(default=DEFAULT_PARAMETER_FAILURE, ge=1e-15, le=0.1)
    verification_failure: float = Field(default=DEFAULT_VERIFICATION_FAILURE, ge=1e-15, le=0.1)
    privacy_failure: float = Field(default=DEFAULT_PRIVACY_FAILURE, ge=1e-15, le=0.1)

    @model_validator(mode="after")
    def validate_transmission_budget(self):
        if self.key_length * self.transmission_multiplier > 65_536:
            raise ValueError("A run may transmit at most 65,536 qubits")
        return self


class TransmissionStats(BaseModel):
    """Statistics about qubit transmission and sifting."""
    total_qubits: int = Field(description="Total qubits transmitted")
    sifted_bits: int = Field(description="Bits remaining after sifting")
    final_key_bits: int = Field(description="Accepted simulated key length")
    sifting_efficiency: float = Field(description="Sifting efficiency percentage")
    key_generation_rate: float = Field(description="Key generation rate percentage")


class SecurityStats(BaseModel):
    """Security and error checking statistics."""
    qber: float | None = Field(description="Matched X-basis QBER percentage")
    errors_found: int = Field(description="Disagreements in matched X rounds")
    bits_checked: int = Field(description="Number of matched X rounds")
    accepted: bool = Field(description="Simulation passed all acceptance checks")
    is_secure: bool = Field(description="Deprecated alias for simulator acceptance")
    security_threshold: float = Field(description="Configured phase-error policy limit in percent")
    eavesdropper_detected: bool = Field(description="Deprecated; simulator does not attribute errors")
    rejection_reason: str | None
    phase_error_upper: float | None
    z_key_bits: int
    extractable_bits: int
    reconciliation_leakage: int
    verification_bits: int
    parameter_failure: float
    verification_failure: float
    privacy_failure: float


class InformationTheoryStats(BaseModel):
    """Information theory metrics."""
    mutual_information: float | None = Field(description="Binary symmetric channel illustration from X QBER")
    secure_key_rate: float = Field(description="Accepted simulated yield percentage (legacy field name)")
    expected_final_bits: int = Field(description="Model extractable-bit budget (legacy field name)")


class PerformanceStats(BaseModel):
    """Overall performance metrics."""
    efficiency_score: float = Field(description="Overall efficiency score (0-100)")
    rating: str = Field(description="Efficiency rating (Excellent/Good/Fair/Poor/Critical)")


class EavesdropperStats(BaseModel):
    """Eavesdropper activity statistics."""
    total_intercepted: int = Field(description="Total qubits intercepted")
    intercept_rate: float = Field(description="Intercept rate")
    bases_used: Dict[str, int] = Field(description="Count of Z and X bases used")
    bits_measured: Dict[str, int] = Field(description="Count of 0s and 1s measured")
    interception_indices: List[int] = Field(description="Indices of intercepted qubits")


class KeyData(BaseModel):
    """Final key in multiple formats."""
    binary: str = Field(description="Key in binary format")
    hex: str = Field(description="Key in hexadecimal format")
    base64: str = Field(description="Key in base64 format")
    length: int = Field(description="Key length in bits")
    quality: Dict = Field(description="Key quality metrics")


class ProtocolResponse(BaseModel):
    """
    Complete response from BB84 protocol execution.
    """
    success: bool = Field(description="Whether protocol completed successfully")
    
    key: KeyData | None = Field(description="Simulated shared key; null when rejected")
    
    transmission: TransmissionStats = Field(description="Transmission statistics")
    
    security: SecurityStats = Field(description="Security statistics")
    
    information_theory: InformationTheoryStats = Field(description="Information theory metrics")
    
    performance: PerformanceStats = Field(description="Performance metrics")
    
    eavesdropper: Optional[EavesdropperStats] = Field(
        default=None,
        description="Eavesdropper statistics (if applicable)"
    )
    
    execution_time_ms: float = Field(description="Protocol execution time in milliseconds")
    
    timestamp: datetime = Field(description="Execution timestamp")
    
    protocol_version: str = Field(default="BB84-1.0", description="Protocol version")
    


class BatchProtocolRequest(BaseModel):
    """Request for executing multiple protocol runs."""
    runs: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Number of protocol runs to execute"
    )
    
    config: ProtocolRequest = Field(description="Configuration for each run")

    @model_validator(mode="after")
    def validate_batch_budget(self):
        if self.runs * self.config.key_length * self.config.transmission_multiplier > 1_000_000:
            raise ValueError("A batch may transmit at most 1,000,000 qubits")
        return self
    
    class Config:
        json_schema_extra = {
            "example": {
                "runs": 10,
                "config": {
                    "key_length": 256,
                    "with_eavesdropper": True,
                    "eavesdropper_intercept_rate": 0.5
                }
            }
        }


class BatchProtocolResponse(BaseModel):
    """Response from batch protocol execution."""
    total_runs: int = Field(description="Total number of runs executed")
    
    successful_runs: int = Field(description="Number of successful runs")
    
    failed_runs: int = Field(description="Number of failed runs")
    
    results: List[ProtocolResponse] = Field(description="Individual run results")
    
    summary: Dict = Field(description="Aggregate statistics across all runs")
    
    execution_time_ms: float = Field(description="Total execution time")


class ProtocolInfoResponse(BaseModel):
    """Information about the BB84 protocol."""
    name: str = Field(default="BB84")
    description: str = Field(
        default="Bennett-Brassard 1984 Quantum Key Distribution Protocol"
    )
    version: str = Field(default="1.0")
    
    features: List[str] = Field(
        default=[
            "Quantum key distribution",
            "Intercept-resend simulation",
            "Finite-block parameter estimation and key budget",
            "Configurable parameters"
        ]
    )
    
    parameters: Dict = Field(
        default={
            "key_length": {
                "type": "integer",
                "min": 64,
                "max": 1024,
                "default": 256,
                "description": "Desired final key length in bits"
            },
            "with_eavesdropper": {
                "type": "boolean",
                "default": False,
                "description": "Enable eavesdropper simulation"
            },
            "eavesdropper_intercept_rate": {
                "type": "float",
                "min": 0.0,
                "max": 1.0,
                "default": 0.5,
                "description": "Fraction of qubits intercepted by Eve"
            }
        }
    )
    
    security_threshold: float = Field(
        default=100 * PHASE_ERROR_LIMIT,
        description="Phase-error policy limit (percentage)"
    )


class SecurityThresholdResponse(BaseModel):
    """Information about security thresholds."""
    qber_threshold: float = Field(
        default=100 * PHASE_ERROR_LIMIT,
        description="Maximum accepted X-derived phase-error bound in percent"
    )
    
    explanation: str = Field(
        default="The simulation rejects runs whose finite-sample phase-error bound exceeds this policy limit. Noise and interception can both raise QBER."
    )
    
    intercept_rate_examples: List[Dict] = Field(
        default=[
            {"intercept_rate": 0.0, "expected_qber": 0.0, "mean_within_policy_limit": True},
            {"intercept_rate": 0.2, "expected_qber": 5.0, "mean_within_policy_limit": True},
            {"intercept_rate": 0.4, "expected_qber": 10.0, "mean_within_policy_limit": True},
            {"intercept_rate": 0.5, "expected_qber": 12.5, "mean_within_policy_limit": False},
            {"intercept_rate": 1.0, "expected_qber": 25.0, "mean_within_policy_limit": False},
        ]
    )


class AnalyzeEavesdropperRequest(BaseModel):
    """Request for analyzing eavesdropper impact."""
    intercept_rates: List[float] = Field(
        default=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
        description="List of intercept rates to analyze"
    )
    
    key_length: int = Field(default=256, ge=64, le=1024)
    
    @field_validator('intercept_rates')
    @classmethod
    def validate_rates(cls, v):
        """Validate that all rates are between 0 and 1."""
        if not all(0.0 <= rate <= 1.0 for rate in v):
            raise ValueError("All intercept rates must be between 0.0 and 1.0")
        return v


class AnalyzeEavesdropperResponse(BaseModel):
    """Response from eavesdropper analysis."""
    analysis: List[Dict] = Field(description="Analysis for each intercept rate")
    
    detection_threshold: float = Field(
        default=0.44,
        description="Noiseless intercept rate whose expected QBER equals the policy limit"
    )
    
    summary: str = Field(
        description="Summary of analysis results"
    )


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(description="Error type")
    message: str = Field(description="Error message")
    details: Optional[str] = Field(default=None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(default="healthy")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: str = Field(default="1.0.0")