import React, { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import gsap from 'gsap';

const ResultVisualization = ({ result, onReset }) => {
    const isHighRisk = result.prediction.includes("High");
    const circleRef = useRef(null);
    const percentageRef = useRef(null);
    const containerRef = useRef(null);

    useEffect(() => {
        // GSAP Circular Progress Animation
        const probabilityPercent = Math.round(result.probability * 100);

        gsap.to(percentageRef.current, {
            innerHTML: probabilityPercent,
            duration: 2,
            snap: { innerHTML: 1 },
            ease: "power2.out"
        });

        const circumference = 2 * Math.PI * 60; // r=60
        const offset = circumference - (probabilityPercent / 100) * circumference;

        gsap.fromTo(circleRef.current,
            { strokeDashoffset: circumference },
            { strokeDashoffset: offset, duration: 2, ease: "power2.out" }
        );

        // subtle float animation for the container
        gsap.to(containerRef.current, {
            y: -10,
            duration: 2,
            repeat: -1,
            yoyo: true,
            ease: "sine.inOut"
        });

    }, [result]);

    const colorConfig = isHighRisk
        ? {
            stroke: '#ff2a2a',
            bg: 'from-danger/10 to-danger/30',
            text: 'text-danger',
            glow: 'shadow-[0_0_30px_rgba(255,42,42,0.6)]'
        }
        : {
            stroke: '#00ffa3',
            bg: 'from-safe/10 to-safe/30',
            text: 'text-safe',
            glow: 'shadow-[0_0_30px_rgba(0,255,163,0.6)]'
        };

    const containerVariants = {
        hidden: { scale: 0.8, opacity: 0 },
        visible: {
            scale: 1,
            opacity: 1,
            transition: {
                type: "spring", stiffness: 200, damping: 20
            }
        }
    };

    return (
        <motion.div
            ref={containerRef}
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className={`glass-panel p-8 w-full max-w-xl mx-auto backdrop-blur-3xl border ${isHighRisk ? 'border-danger/50' : 'border-safe/50'} ${colorConfig.glow}`}
        >
            <div className="flex flex-col items-center">
                {/* Animated Circular Progress */}
                <div className="relative w-48 h-48 mb-8 flex items-center justify-center">
                    <svg className="w-full h-full transform -rotate-90">
                        {/* Background Circle */}
                        <circle
                            cx="96" cy="96" r="60"
                            fill="transparent"
                            stroke="rgba(255,255,255,0.1)"
                            strokeWidth="12"
                        />
                        {/* Progress Circle */}
                        <circle
                            ref={circleRef}
                            cx="96" cy="96" r="60"
                            fill="transparent"
                            stroke={colorConfig.stroke}
                            strokeWidth="12"
                            strokeDasharray={2 * Math.PI * 60}
                            strokeLinecap="round"
                            className="drop-shadow-2xl transition-all"
                        />
                    </svg>
                    <div className="absolute flex flex-col items-center justify-center">
                        <span className={`text-4xl font-bold font-mono tracking-tighter ${colorConfig.text}`}>
                            <span ref={percentageRef}>0</span>%
                        </span>
                        <span className="text-xs text-gray-400 uppercase tracking-widest mt-1">Probability</span>
                    </div>
                </div>

                {/* Prediction Status */}
                <motion.div
                    initial={{ y: 20, opacity: 0 }}
                    animate={{ y: 0, opacity: 1 }}
                    transition={{ delay: 0.5 }}
                    className="text-center w-full"
                >
                    <h2 className={`text-3xl font-bold uppercase tracking-widest ${colorConfig.text} mb-4`}>
                        {result.prediction}
                    </h2>

                    <div className={`p-4 rounded-xl bg-gradient-to-br ${colorConfig.bg} border border-glassBorder backdrop-blur-sm mb-8`}>
                        <p className="text-sm md:text-base leading-relaxed text-gray-200">
                            {result.advice}
                        </p>
                    </div>
                </motion.div>

                {/* Action Button */}
                <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={onReset}
                    className="px-8 py-3 bg-glassBg border border-glassBorder rounded-full text-white font-medium uppercase tracking-widest hover:bg-white/10 transition-colors duration-300"
                >
                    Analyze Again
                </motion.button>
            </div>
        </motion.div>
    );
};

export default ResultVisualization;
