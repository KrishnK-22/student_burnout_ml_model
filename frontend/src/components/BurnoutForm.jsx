import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Activity, BookOpen, Brain, Clock, Users, Zap } from 'lucide-react';

const inputVariants = {
    focus: { scale: 1.02, boxShadow: '0 0 15px rgba(0, 240, 255, 0.4)' },
    blur: { scale: 1, boxShadow: '0 0 0px rgba(0,240,255,0)' }
};

const BurnoutForm = ({ onSubmit, isLoading }) => {
    const [formData, setFormData] = useState({
        quiz_avg_3w: 75,
        delay_avg_3w: 1,
        attendance_avg_3w: 85,
        quiz_trend: 0,
        attendance_trend: 0,
        quiz_std_3w: 5,
        study_sessions: 4,
        deadline_load: 3
    });

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: Number(value)
        }));
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        onSubmit(formData);
    };

    const inputs = [
        { name: 'quiz_avg_3w', label: 'Quiz Avg (3 Weeks)', min: 0, max: 100, icon: <BookOpen size={18} className="text-accentBlue" /> },
        { name: 'delay_avg_3w', label: 'Delay Avg (Days)', min: 0, max: 14, icon: <Clock size={18} className="text-red-400" /> },
        { name: 'attendance_avg_3w', label: 'Attendance Avg (%)', min: 0, max: 100, icon: <Users size={18} className="text-accentPurple" /> },
        { name: 'quiz_trend', label: 'Quiz Trend (-20/20)', min: -20, max: 20, icon: <Activity size={18} className="text-yellow-400" /> },
        { name: 'attendance_trend', label: 'Attendance Trend', min: -20, max: 20, icon: <Activity size={18} className="text-yellow-400" /> },
        { name: 'quiz_std_3w', label: 'Quiz Std Dev', min: 0, max: 30, icon: <Brain size={18} className="text-green-400" /> },
        { name: 'study_sessions', label: 'Study Sessions/Wk', min: 0, max: 14, icon: <BookOpen size={18} className="text-blue-400" /> },
        { name: 'deadline_load', label: 'Deadline Load', min: 0, max: 10, icon: <Zap size={18} className="text-red-400" /> },
    ];

    return (
        <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, type: 'spring' }}
            className="glass-panel p-8 w-full max-w-xl mx-auto backdrop-blur-3xl"
        >
            <div className="text-center mb-8">
                <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-accentBlue to-purple-500 inline-block">
                    Neural State Analysis
                </h2>
                <p className="text-gray-400 mt-2 text-sm">Quantify your cognitive load</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {inputs.map((field, idx) => (
                        <motion.div
                            key={field.name}
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: idx * 0.1 }}
                            className="flex flex-col space-y-2"
                        >
                            <label className="text-xs uppercase tracking-widest text-gray-300 font-semibold flex items-center gap-2">
                                {field.icon} {field.label}
                            </label>

                            <div className="relative group">
                                <motion.input
                                    variants={inputVariants}
                                    whileFocus="focus"
                                    initial="blur"
                                    type="range"
                                    name={field.name}
                                    min={field.min}
                                    max={field.max}
                                    value={formData[field.name]}
                                    onChange={handleChange}
                                    className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-accentBlue hover:accent-accentPurple transition-all"
                                />
                                <div className="absolute -top-8 right-0 bg-glassBg border border-glassBorder px-3 py-1 rounded text-accentBlue font-mono text-sm shadow-xl">
                                    {formData[field.name]}
                                </div>
                            </div>
                        </motion.div>
                    ))}
                </div>

                <motion.button
                    whileHover={{ scale: 1.05, textShadow: "0px 0px 8px rgb(255,255,255)" }}
                    whileTap={{ scale: 0.95 }}
                    disabled={isLoading}
                    className="w-full mt-6 bg-gradient-to-r from-accentBlue/20 to-accentPurple/20 border border-accentBlue/50 hover:bg-accentBlue/30 text-white py-4 rounded-xl font-bold uppercase tracking-widest transition-all glow-pulse disabled:opacity-50 flex justify-center items-center gap-2"
                >
                    {isLoading ? (
                        <motion.div
                            animate={{ rotate: 360 }}
                            transition={{ repeat: Infinity, duration: 1, ease: "linear" }}
                            className="w-5 h-5 border-2 border-white border-t-transparent rounded-full"
                        />
                    ) : (
                        'Analyze State'
                    )}
                </motion.button>
            </form>
        </motion.div>
    );
};

export default BurnoutForm;
