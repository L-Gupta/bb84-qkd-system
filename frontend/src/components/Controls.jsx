import { Radio, Zap, Lock, Loader2 } from 'lucide-react';

const FAILURE_PROBABILITIES = {
  parameter_failure: 'Parameter estimation',
  verification_failure: 'Key agreement verification',
  privacy_failure: 'Privacy amplification',
};

function ProbabilitySlider({ label, value, onChange, min = 0, max = 100, disabled }) {
  return (
    <label className="block text-white font-semibold">
      <span>{label} ({Math.round(value * 100)}%)</span>
      <input
        type="range"
        className="block w-full mt-2"
        value={Math.round(value * 100)}
        onChange={(event) => onChange(Number(event.target.value) / 100)}
        min={min}
        max={max}
        disabled={disabled}
      />
    </label>
  );
}

export default function Controls({ config, setConfig, loading, onRunProtocol, error, backendReady }) {
  const disabled = loading || !backendReady;
  const maxMultiplier = Math.min(256, Math.floor(65_536 / (config.key_length || 64)));
  const update = (name, value) => setConfig((previous) => ({ ...previous, [name]: value }));
  const updateNumber = (name, input) => update(name, input.value === '' ? '' : input.valueAsNumber);

  return (
    <form
      className="bg-white/10 backdrop-blur-lg rounded-xl p-6 mb-6 border border-white/20"
      onSubmit={(event) => {
        event.preventDefault();
        onRunProtocol();
      }}
    >
      <h2 className="text-2xl font-bold text-white mb-4 flex items-center gap-2">
        <Zap className="w-6 h-6 text-yellow-400" />
        Simulation Configuration
      </h2>

      <div className="grid md:grid-cols-2 gap-6">
        <label className="block text-white font-semibold">
          Requested key length (bits)
          <input
            type="number"
            value={config.key_length}
            onChange={(event) => updateNumber('key_length', event.target)}
            className="mt-2 w-full px-4 py-2 bg-white/20 border border-white/30 rounded-lg text-white"
            min="64"
            max="1024"
            required
            disabled={disabled}
          />
          <span className="text-sm font-normal text-blue-200">
            The simulator may return fewer bits or reject a short transmission block.
          </span>
        </label>
        <label className="block text-white font-semibold">
          Transmission multiplier
          <input
            type="number"
            value={config.transmission_multiplier}
            onChange={(event) => updateNumber('transmission_multiplier', event.target)}
            className="mt-2 w-full px-4 py-2 bg-white/20 border border-white/30 rounded-lg text-white"
            min="2"
            max={maxMultiplier}
            required
            disabled={disabled}
          />
          <span className="text-sm font-normal text-blue-200">
            {config.key_length * config.transmission_multiplier} transmissions
          </span>
        </label>

        <ProbabilitySlider
          label="Probability of choosing Z"
          value={config.basis_z_probability}
          onChange={(value) => update('basis_z_probability', value)}
          min={1}
          max={99}
          disabled={disabled}
        />
        <ProbabilitySlider
          label="Measurement flip probability"
          value={config.channel_error_rate}
          onChange={(value) => update('channel_error_rate', value)}
          max={50}
          disabled={disabled}
        />
        <ProbabilitySlider
          label="Transmission loss probability"
          value={config.loss_rate}
          onChange={(value) => update('loss_rate', value)}
          disabled={disabled}
        />
        <label className="flex items-center gap-3 text-white font-semibold">
          <Radio className="w-5 h-5 text-red-400" />
          Simulate intercept-resend
          <input
            type="checkbox"
            checked={config.with_eavesdropper}
            onChange={(event) => update('with_eavesdropper', event.target.checked)}
            className="w-5 h-5"
            disabled={disabled}
          />
        </label>
        {config.with_eavesdropper && (
          <ProbabilitySlider
            label="Interception probability"
            value={config.eavesdropper_intercept_rate}
            onChange={(value) => update('eavesdropper_intercept_rate', value)}
            disabled={disabled}
          />
        )}
      </div>

      <details className="mt-6 text-white">
        <summary className="cursor-pointer font-semibold">Finite-key failure probabilities</summary>
        <div className="grid md:grid-cols-3 gap-4 mt-4">
          {Object.entries(FAILURE_PROBABILITIES).map(([name, label]) => (
            <label key={name} className="block">
              {label}
              <input
                type="number"
                value={config[name]}
                onChange={(event) => updateNumber(name, event.target)}
                className="mt-2 w-full px-4 py-2 bg-white/20 border border-white/30 rounded-lg text-white"
                min="1e-15"
                max="0.1"
                step="any"
                required
                disabled={disabled}
                onInvalid={(event) => { event.currentTarget.closest('details').open = true; }}
              />
            </label>
          ))}
        </div>
      </details>

      <button
        type="submit"
        disabled={disabled}
        className="mt-6 w-full bg-gradient-to-r from-cyan-500 to-blue-500 hover:from-cyan-600 hover:to-blue-600 text-white font-bold py-3 px-6 rounded-lg transition-all disabled:opacity-50 flex items-center justify-center gap-2"
      >
        {loading ? (
          <>
            <Loader2 className="w-5 h-5 animate-spin" />
            Running simulation…
          </>
        ) : !backendReady ? (
          'Backend unavailable'
        ) : (
          <>
            <Lock className="w-5 h-5" />
            Run BB84 Simulation
          </>
        )}
      </button>

      {error && (
        <p role="alert" className="mt-4 bg-red-500/20 border border-red-400/30 rounded-lg p-4 text-red-300 font-semibold">
          {error}
        </p>
      )}
    </form>
  );
}
