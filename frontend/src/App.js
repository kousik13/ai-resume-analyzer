import React, { useState } from "react";
import axios from "axios";
import { motion } from "framer-motion";

function App() {
  const [resume, setResume] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [dark, setDark] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!resume || !jobDescription) return;

    const formData = new FormData();
    formData.append("resume", resume);
    formData.append("job_description", jobDescription);

    try {
      setLoading(true);
      const response = await axios.post(
        "http://127.0.0.1:5000/analyze",
        formData
      );
      setData(response.data);
      setLoading(false);
    } catch {
      alert("Backend error");
      setLoading(false);
    }
  };

  return (
    <div className={`${dark ? "dark" : ""}`}>
      <div className="min-h-screen bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-500 dark:from-gray-900 dark:to-black flex items-center justify-center p-8 transition-all duration-500">

        {/* Floating Glow Circles */}
        <div className="absolute w-72 h-72 bg-purple-400 opacity-20 blur-3xl rounded-full top-10 left-10 animate-pulse"></div>
        <div className="absolute w-72 h-72 bg-blue-400 opacity-20 blur-3xl rounded-full bottom-10 right-10 animate-pulse"></div>

        <div className="relative backdrop-blur-xl bg-white/30 dark:bg-white/10 border border-white/40 rounded-3xl shadow-2xl p-10 w-full max-w-5xl transition-all duration-500">

          {/* Dark Mode Toggle */}
          <div className="flex justify-end mb-4">
            <button
              onClick={() => setDark(!dark)}
              className="px-4 py-2 bg-black/20 text-white rounded-full hover:bg-black/40 transition"
            >
              {dark ? "Light Mode ☀️" : "Dark Mode 🌙"}
            </button>
          </div>

          <h1 className="text-4xl font-bold text-center text-white mb-10">
            AI Resume ATS Optimizer
          </h1>

          <form onSubmit={handleSubmit} className="space-y-6">

            <input
              type="file"
              accept=".pdf"
              onChange={(e) => setResume(e.target.files[0])}
              className="w-full p-3 rounded-xl bg-white/50 backdrop-blur border border-white/30 text-black"
            />

            <textarea
              rows="6"
              placeholder="Paste Job Description..."
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              className="w-full p-4 rounded-xl bg-white/50 backdrop-blur border border-white/30 text-black"
            />

            <button
              className="w-full bg-indigo-600 hover:scale-105 hover:shadow-xl transition-all duration-300 text-white p-3 rounded-xl font-semibold"
            >
              {loading ? "Analyzing..." : "Analyze Resume"}
            </button>

          </form>

          {data && (
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-12 space-y-10 text-white"
            >

              {/* Animated Score Cards */}
              <div className="grid grid-cols-3 gap-6">

                <ScoreCard title="Before" value={data.scores.before.overall} color="bg-red-500" />
                <ScoreCard title="After" value={data.scores.after.overall} color="bg-green-500" />
                <ScoreCard title="Improvement" value={data.scores.improvement} color="bg-blue-500" />

              </div>

              {/* Animated Progress */}
              <div className="space-y-5">
                <Progress label="Semantic Match" value={data.scores.after.semantic} />
                <Progress label="Keyword Match" value={data.scores.after.keyword} />
                <Progress label="Skill Match" value={data.scores.after.skill} />
              </div>

              {/* Skills */}
              <div className="grid grid-cols-2 gap-8">

                <SkillSection
                  title="Matched Skills"
                  skills={data.skills_analysis.matched_skills_after}
                  green
                />

                <SkillSection
                  title="Missing Skills"
                  skills={data.skills_analysis.missing_skills_after}
                />

              </div>

              {/* Resume Preview */}
              <div>
                <h2 className="text-xl font-bold mb-3">Optimized Resume</h2>
                <textarea
                  className="w-full h-64 p-4 rounded-xl bg-white/50 text-black"
                  value={data.optimized_resume}
                  readOnly
                />
              </div>

            </motion.div>
          )}

        </div>
      </div>
    </div>
  );
}

const ScoreCard = ({ title, value, color }) => {
  return (
    <motion.div
      initial={{ scale: 0.8 }}
      animate={{ scale: 1 }}
      className={`p-6 rounded-2xl text-white text-center shadow-xl ${color} hover:scale-105 transition`}
    >
      <h3 className="text-lg">{title}</h3>
      <CountUp value={value} />
    </motion.div>
  );
};

const CountUp = ({ value }) => {
  return (
    <motion.p
      className="text-3xl font-bold"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 1 }}
    >
      {value}%
    </motion.p>
  );
};

const Progress = ({ label, value }) => (
  <div>
    <p className="font-semibold">{label} ({value}%)</p>
    <div className="w-full bg-white/30 h-3 rounded-full mt-1">
      <motion.div
        initial={{ width: 0 }}
        animate={{ width: `${value}%` }}
        transition={{ duration: 1 }}
        className="bg-indigo-400 h-3 rounded-full"
      />
    </div>
  </div>
);

const SkillSection = ({ title, skills, green }) => (
  <div>
    <h3 className="text-lg font-bold mb-3">{title}</h3>
    <div className="flex flex-wrap gap-2">
      {skills.map((skill, i) => (
        <span
          key={i}
          className={`px-3 py-1 rounded-full text-sm text-white ${
            green ? "bg-green-500" : "bg-red-500"
          } hover:scale-110 transition`}
        >
          {skill}
        </span>
      ))}
    </div>
  </div>
);

export default App;
