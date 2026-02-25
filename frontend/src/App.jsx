import React, { useState } from 'react';
import axios from 'axios';
import { AnimatePresence, motion } from 'framer-motion';
import ParticleBackground from './components/ParticleBackground';
import BurnoutForm from './components/BurnoutForm';
import ResultVisualization from './components/ResultVisualization';
import { AlertTriangle } from 'lucide-react';

function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handlePredict = async (formData) => {
    setLoading(true);
    setError(null);
    try {
      // Connect to Flask Backend Running on port 5000
      const response = await axios.post('http://localhost:5000/predict', formData);

      // Simulate slight network delay for dramatic futuristic effect
      setTimeout(() => {
        setResult(response.data);
        setLoading(false);
      }, 1000);

    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || "Failed to connect to the predictive engine. Ensure backend is running.");
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
  };

  return (
    <div className="min-h-screen font-sans text-white relative selection:bg-accentBlue/30">
      {/* 3D Background */}
      <ParticleBackground />

      {/* Main Content Overlay */}
      <main className="relative z-10 min-h-screen flex flex-col items-center justify-center p-4">

        {/* Header */}
        <motion.header
          initial={{ opacity: 0, y: -50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1, ease: "easeOut" }}
          className="absolute top-8 w-full text-center pointer-events-none"
        >
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tighter mix-blend-screen text-gradient drop-shadow-[0_0_15px_rgba(0,240,255,0.8)]">
            AuraCore
          </h1>
          <p className="text-xs uppercase tracking-[0.3em] mt-2 text-accentBlue opacity-80">
            Cognitive Overload Monitor
          </p>
        </motion.header>

        {/* Dynamic Warning Notification */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9, y: 50 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 50 }}
              className="absolute top-24 z-50 bg-danger/20 border border-danger p-4 rounded-xl flex items-center gap-3 backdrop-blur-xl shadow-[0_0_20px_rgba(255,42,42,0.3)] max-w-lg w-full"
            >
              <AlertTriangle className="text-danger flex-shrink-0" />
              <p className="text-sm font-medium text-white/90">{error}</p>
            </motion.div>
          )}
        </AnimatePresence>

        {/* View Transition Area */}
        <div className="w-full max-w-2xl transform-gpu mt-20">
          <AnimatePresence mode="wait">
            {!result ? (
              <motion.div
                key="form"
                exit={{ opacity: 0, filter: 'blur(10px)', scale: 0.95 }}
                transition={{ duration: 0.5 }}
              >
                <BurnoutForm onSubmit={handlePredict} isLoading={loading} />
              </motion.div>
            ) : (
              <motion.div
                key="result"
                initial={{ opacity: 0, filter: 'blur(10px)', scale: 1.05 }}
                animate={{ opacity: 1, filter: 'blur(0px)', scale: 1 }}
                transition={{ duration: 0.6 }}
              >
                <ResultVisualization result={result} onReset={handleReset} />
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}

export default App;
