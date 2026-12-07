export default function Dashboard({ result }) {
  const { security, transmission } = result;
  const metrics = [
    ['Model extractable bits', security.extractable_bits],
    ['Reconciliation leakage (bits)', security.reconciliation_leakage],
    ['Verification tag (bits)', security.verification_bits],
    ['Output bits per transmission', (transmission.key_generation_rate / 100).toFixed(4)],
  ];

  return (
    <section className="bg-white/10 backdrop-blur-lg rounded-xl p-6 border border-white/20">
      <h2 className="text-2xl font-bold text-white mb-4">Finite-key budget</h2>
      <dl className="grid md:grid-cols-4 gap-4">
        {metrics.map(([label, value]) => (
          <div key={label} className="bg-indigo-500/20 rounded-lg p-4 border border-indigo-400/30">
            <dt className="text-indigo-300 text-sm mb-1">{label}</dt>
            <dd className="text-white text-2xl font-bold">{value ?? 'Unavailable'}</dd>
          </div>
        ))}
      </dl>
      <p className="mt-3 text-blue-200 text-sm">
        {result.protocol_version} · {result.execution_time_ms.toFixed(1)} ms
      </p>
    </section>
  );
}
