import { Lock } from 'lucide-react';

export default function SecretKey({ result }) {
  if (result.success !== true || result.security.accepted !== true || !result.key?.length) {
    return null;
  }

  return (
    <section className="bg-white/10 backdrop-blur-lg rounded-xl p-6 border border-white/20">
      <h2 className="text-2xl font-bold text-white mb-2 flex items-center gap-2">
        <Lock className="w-6 h-6 text-cyan-400" />
        Simulated key ({result.key.length} bits)
      </h2>
      <p className="text-sm text-blue-200 mb-4">
        The API and browser expose this educational output. Keep it out of cryptographic use.
      </p>
      <dl className="bg-black/30 rounded-lg p-4 border border-cyan-400/30">
        <dt className="text-cyan-300 text-xs mb-2 font-mono">Binary</dt>
        <dd className="text-white font-mono text-sm break-all mb-4">{result.key.binary}</dd>
        <dt className="text-cyan-300 text-xs mb-2 font-mono">Hexadecimal</dt>
        <dd className="text-white font-mono text-lg break-all">{result.key.hex}</dd>
      </dl>
    </section>
  );
}
