import { Shield, AlertCircle } from 'lucide-react';

const REJECTION_REASONS = {
  insufficient_sample: 'The run produced no matched X-basis test bits.',
  insufficient_key_material: 'The run produced insufficient matched Z-basis key material.',
  phase_error_limit: 'The phase-error upper bound exceeded the acceptance limit.',
  insufficient_entropy: 'The finite-key budget left no extractable bits.',
  reconciliation_failed: 'Alice and Bob’s reconciled bits failed agreement verification.',
};

export default function ErrorRate({ result }) {
  const {
    accepted,
    rejection_reason: rejectionReason,
    qber,
    bits_checked: bitsChecked,
    errors_found: errorsFound,
    phase_error_upper: phaseErrorUpper,
    parameter_failure: parameterFailure,
    security_threshold: phaseErrorLimit,
  } = result.security;

  return (
    <section className="bg-white/10 backdrop-blur-lg rounded-xl p-6 border border-white/20" aria-live="polite">
      <h2 className="text-2xl font-bold text-white mb-4 flex items-center gap-2">
        {accepted === true
          ? <Shield className="w-6 h-6 text-green-400" />
          : <AlertCircle className="w-6 h-6 text-yellow-300" />}
        {accepted === true ? 'Simulation accepted' : 'No accepted key'}
      </h2>
      {rejectionReason && (
        <p className="text-yellow-200 mb-4">{REJECTION_REASONS[rejectionReason] ?? rejectionReason}</p>
      )}
      <dl className="grid md:grid-cols-2 gap-4">
        <div>
          <dt className="text-blue-200 mb-2">Observed X-basis QBER</dt>
          <dd className="text-3xl text-white font-bold">
            {qber == null ? 'Unavailable' : `${qber.toFixed(2)}%`}
          </dd>
          <dd className="text-sm text-blue-300 mt-2">
            {errorsFound} errors in {bitsChecked} disclosed test bits
          </dd>
        </div>
        <div>
          <dt className="text-blue-200 mb-2">Z-basis phase-error upper bound</dt>
          <dd className="text-3xl text-white font-bold">
            {phaseErrorUpper == null ? 'Unavailable' : `${phaseErrorUpper.toFixed(2)}%`}
          </dd>
          {phaseErrorLimit != null && (
            <dd className="text-sm text-blue-300 mt-2">Acceptance limit {phaseErrorLimit.toFixed(1)}%</dd>
          )}
          {parameterFailure != null && (
            <dd className="text-sm text-blue-300 mt-2">
              Sampling failure probability ≤ {parameterFailure.toExponential(1)} under the model
            </dd>
          )}
        </div>
      </dl>
    </section>
  );
}
