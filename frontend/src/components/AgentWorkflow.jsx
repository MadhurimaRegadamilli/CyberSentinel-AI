import { motion } from "framer-motion";
import { BrainCircuit, Check, Circle, Shield, Sparkles } from "lucide-react";

const agents = [
  { name: "Sentinel", label: "Behaviour analysis", icon: Shield, key: "sentinel" },
  { name: "Cortex", label: "Historical context", icon: BrainCircuit, key: "cortex" },
  { name: "Guardian", label: "Risk assessment", icon: Sparkles, key: "guardian" },
];

export default function AgentWorkflow({ result }) {
  return (
    <div className="agent-flow">
      {agents.map((agent, index) => {
        const Icon = agent.icon;
        const output = result?.[agent.key];
        const active = Boolean(output);
        return (
          <motion.article
            key={agent.key}
            className={`agent-step ${active ? "complete" : ""}`}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.12 }}
          >
            <div className="agent-step-head">
              <span className="agent-icon"><Icon size={18} /></span>
              <span className="agent-step-index">0{index + 1}</span>
              {active ? <Check className="agent-check" size={16} /> : <Circle className="agent-idle" size={15} />}
            </div>
            <h3>{agent.name}</h3>
            <p>{agent.label}</p>
            {agent.key === "sentinel" && output && (
              <div className="agent-result">{output.reasons.length} profile deviation{output.reasons.length === 1 ? "" : "s"} · {output.risk_score}/100 signal</div>
            )}
            {agent.key === "cortex" && output && (
              <div className="agent-result">{output.enabled ? `${output.memories.length} recalled memories` : "Memory disabled for this run"}</div>
            )}
            {agent.key === "guardian" && output && <div className="agent-result">Human review required</div>}
          </motion.article>
        );
      })}
    </div>
  );
}
