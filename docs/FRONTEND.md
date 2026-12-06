# BB84 Quantum Key Distribution - Frontend

Interactive React web dashboard for the BB84 Quantum Key Distribution protocol simulator.

## Features

- Configure the transmission budget, basis bias, symmetric measurement noise, losses, and intercept-resend probability.
- Set the parameter estimation, agreement verification, and privacy amplification failure parameters.
- Compare observed X-basis QBER with the finite-sample upper bound on the Z-basis phase error.
- Inspect modeled extractable bits, reconciliation leakage, verification tag length, and output yield.
- View binary and hexadecimal educational output when the simulator accepts a run. Rejected runs have no key display.

## 🏗️ Project Structure

```
src/
├── components/
│   ├── Controls.jsx         # Protocol configuration controls
│   ├── Statistics.jsx       # Transmission statistics display
│   ├── ErrorRate.jsx        # Acceptance and phase estimation
│   ├── Dashboard.jsx        # Finite-key budget
│   ├── SecretKey.jsx        # Final key display
│   └── ProtocolInfo.jsx     # Protocol explanation
├── services/
│   └── api.js               # Backend API client
├── App.jsx                  # Main application component
├── main.jsx                 # Entry point
├── index.css                # Global styles
└── App.css                  # Component styles

public/                       # Static assets
```

## 🚀 Getting Started

### Prerequisites
- Node.js 20.19+ or 22.12+
- npm or yarn
- Backend running on `http://localhost:8000`

### Installation

```bash
# Install dependencies
npm ci

# Start development server
npm run dev
```

The application will open at `http://localhost:3000` with hot module reloading (HMR).

### Build for Production

```bash
# Build optimized bundle
npm run build

# Preview production build
npm run preview
```

## 🔌 API Integration

The frontend communicates with the FastAPI backend via:

The browser uses `/api` by default. For local development, Vite proxies this path to `http://localhost:8000`. Set `VITE_API_URL=http://localhost:8000/api` in `.env.local` to override it.

- `GET /api/health` checks backend availability.
- `POST /api/protocol/execute` returns transmission statistics, a finite-key analysis, and a nullable key.

The dashboard displays output only when both the run and its finite-key checks report acceptance and the response contains a nonempty key. Starting another run clears the previous result. Backend or input errors are reported separately from a protocol rejection. These checks describe an educational simulation with ideal devices and an assumed authenticated classical channel. The API exposes accepted keys to the browser.

The transmission budget is the requested key length multiplied by the transmission multiplier. Short blocks can abort at the default sampling failure probability, even with zero observed errors. Requesting 64 bits with the default multiplier sends only 2,048 qubits. Raising the multiplier increases the number of test and key rounds. The dashboard caps the total budget at 65,536 transmissions.

To check the integration locally, run a clean simulation with the defaults and confirm that the key and finite-key budget appear. Then set loss to 100% and run again. The dashboard should show the missing X-basis sample, mark the QBER and upper bound as unavailable, and display zero accepted output bits with no key panel.

## 📦 Dependencies

### Core
- **react**: UI framework
- **react-dom**: DOM rendering

### UI & Styling
- **tailwindcss**: Utility-first CSS
- **lucide-react**: Icon library

### API & State
- **axios**: HTTP client

### Build & Development
- **vite**: Fast build tool
- **@vitejs/plugin-react**: React support for Vite

## 🛠️ Development

### Adding New Components

Create a new component in `src/components/`:

```jsx
import React from 'react';

export default function MyComponent({ prop }) {
  return (
    <div>
      {/* Component JSX */}
    </div>
  );
}
```

Import and use in `App.jsx`.

### Styling

Uses **Tailwind CSS** utility classes. Customize in `tailwind.config.js`.

### API Calls

Use the `api` service from `src/services/api.js`:

```javascript
import api from './services/api';

const result = await api.executeProtocol(config);
const health = await api.healthCheck();
```

## 📊 Available Scripts

```bash
npm run dev      # Start development server
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint (if configured)
```

## 🐛 Troubleshooting

### Backend Not Connecting
- Ensure backend is running on `http://localhost:8000`
- Check `.env.local` has correct `VITE_API_URL`
- Browser console will show connection errors

### Components Not Rendering
- Check browser console for React errors
- Verify props are passed correctly from `App.jsx`
- Ensure component files export default function

### Styling Issues
- Rebuild Tailwind with `npm run dev`
- Clear browser cache (Ctrl+Shift+Delete)
- Check CSS specificity in custom styles

## 📚 Learn More

- [React Documentation](https://react.dev)
- [Vite Guide](https://vitejs.dev/guide/)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Axios Documentation](https://axios-http.com/)

## 📝 License

MIT License - See root [LICENSE](../LICENSE) file

