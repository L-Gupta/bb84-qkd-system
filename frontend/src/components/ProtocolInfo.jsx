export default function ProtocolInfo() {
  return (
    <section className="mt-8 bg-white/5 backdrop-blur-lg rounded-xl p-6 border border-white/10">
      <h2 className="text-xl font-bold text-white mb-3">How the simulator works</h2>
      <ol className="text-blue-200 space-y-2 text-sm list-decimal pl-5">
        <li>Alice encodes random bits in the Z or X basis. Bob chooses his measurement bases independently.</li>
        <li>They discard transmissions that were lost and detections where their bases differ.</li>
        <li>They disclose matched X-basis bits to estimate an upper bound on phase errors in the Z-basis key material.</li>
        <li>They reconcile and verify the Z-basis bits, then use Toeplitz hashing to extract a key within the model’s finite-key budget.</li>
      </ol>
      <p className="text-blue-200 mt-3 text-sm">
        The model assumes ideal devices and authenticated classical messages. Noise and intercept-resend both
        cause errors, so the acceptance decision alone cannot identify eavesdropping.
      </p>
    </section>
  );
}
