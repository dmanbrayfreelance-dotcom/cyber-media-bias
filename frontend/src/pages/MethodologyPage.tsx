import React from 'react';
import { BookOpen, Shield, Code, Cpu, BarChart2, Layers, Compass, Target, Languages, FileText } from 'lucide-react';

export const MethodologyPage: React.FC = () => {
  return (
    <div className="max-w-5xl mx-auto space-y-8 animate-fadeIn">
      {/* Methodology Header Banner */}
      <div className="bg-white border border-slate-100 rounded-3xl sm:rounded-4xl p-8 sm:p-12 shadow-clean">
        <div className="inline-flex items-center space-x-2 px-3.5 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-3">
          <span>Theoretical & Empirical Framework</span>
          <span>•</span>
          <span>Computational Media Bias Quantification</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight leading-tight">
          Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting
        </h1>
        <p className="text-sm text-slate-600 mt-4 leading-relaxed font-sans">
          CyberBiasLens Pro implements the foundational mathematical apparatus, statistical engines, and machine learning models for cybersecurity journalism bias analysis, alongside seven analytical extensions: Sensationalism vs Technical Substance Index (SSTI), Cross-Source Convergence/Divergence Scoring, Under-Reported Blind Spot Detection, Source Credibility Quadrant Mapping, Multi-Language Regional Gap Analysis, Interactive What-If Bayesian Prior Simulation, and Automated Executive Audit Brief Exports.
        </p>
      </div>

      {/* Mathematical Modules Grid */}
      <div className="space-y-6">
        {/* Module 1: Structured Attribute Extraction */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
          <div className="flex items-center space-x-3 mb-3">
            <div className="p-2.5 bg-orange-50 rounded-2xl text-orange-600 border border-orange-200">
              <Code className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900">1. Structured Attribute Extraction & Normalization</h2>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Raw cybersecurity articles and unstructured reports are ingested and parsed into normalized tuple representations:
          </p>
          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200 font-mono text-xs text-orange-700 my-3 font-bold">
            E = (attack_type, affected_industry, location, source_domain, significance_score, framing)
          </div>
          <ul className="text-xs text-slate-600 space-y-1.5 list-disc pl-5">
            <li><strong>Source Domain Normalization:</strong> Extracted via canonical regex <code className="text-orange-600 font-bold">https?://([^/]+)</code>, stripping subdomains and URL paths.</li>
            <li><strong>CVE Identification:</strong> Regex extraction of standardized vulnerability identifiers <code className="text-orange-600 font-bold">CVE-\d&#123;4&#125;-\d&#123;4,7&#125;</code>.</li>
            <li><strong>Significance Metric (0–5):</strong> Integer scale reflecting potential systemic risk, critical infrastructure disruption, and exploitability.</li>
          </ul>
        </div>

        {/* Module 2: Chi-Square Test of Independence */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
          <div className="flex items-center space-x-3 mb-3">
            <div className="p-2.5 bg-orange-50 rounded-2xl text-orange-600 border border-orange-200">
              <BarChart2 className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900">2. Chi-Square (χ²) Tests of Independence</h2>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Evaluates the null hypothesis (H₀) that reporting on cybersecurity threat dimensions (Attack Type, Industry, Location) is statistically independent of the news reporting outlet:
          </p>
          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200 font-mono text-xs text-slate-900 my-3 text-center font-bold">
            χ² = Σ [ (O_ij - E_ij)² / E_ij ] &nbsp;&nbsp;|&nbsp;&nbsp; df = (r - 1)(c - 1)
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            When p &lt; 0.05, H₀ is rejected, proving empirical media bias where outlets exhibit persistent structural biases (e.g., disproportionately fixating on Ransomware or skipping Supply Chain incidents).
          </p>
        </div>

        {/* Module 3: Shannon Entropy & KL Divergence */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
          <div className="flex items-center space-x-3 mb-3">
            <div className="p-2.5 bg-orange-50 rounded-2xl text-orange-600 border border-orange-200">
              <Shield className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900">3. Shannon Entropy (H) & Kullback-Leibler (KL) Divergence</h2>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Shannon entropy measures reporting diversity and topic concentration per outlet:
          </p>
          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200 font-mono text-xs text-slate-900 my-3 text-center font-bold">
            H(X) = - Σ [ P(x_i) · log₂ P(x_i) ] &nbsp;&nbsp;|&nbsp;&nbsp; H_norm = H(X) / log₂(K)
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            High normalized entropy (H_norm &gt; 0.75) characterizes generalist outlets (BBC, Reuters) with broad coverage; low entropy denotes specialized or fixated outlets (Krebs, The Register). Relative divergence between two outlets P and Q is evaluated via KL Divergence D_KL(P || Q) with Laplace smoothing.
          </p>
        </div>

        {/* Module 4: Multinomial Logistic Regression & SHAP */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
          <div className="flex items-center space-x-3 mb-3">
            <div className="p-2.5 bg-orange-50 rounded-2xl text-orange-600 border border-orange-200">
              <Cpu className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900">4. Multinomial Logistic Regression & SHAP Explainability</h2>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Predicts threat classes and framing tendencies using multinomial categorical cross-entropy, benchmarked against One-Vs-Rest (OVR) Logistic Regression, Multinomial Naive Bayes, and Linear SGD baselines.
          </p>
          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200 font-mono text-xs text-slate-900 my-3 text-center font-bold">
            P(Y = k | X) = exp(w_k^T x) / Σ_j exp(w_j^T x)
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            SHAP (SHapley Additive exPlanations) values provide local feature attribution showing exactly which linguistic tokens push the prediction toward specific threat classes or alarmist framing.
          </p>
        </div>

        {/* Module 5: Novel Pro Extensions */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2.5 bg-orange-50 rounded-2xl text-orange-600 border border-orange-200">
              <Compass className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900">5. Novel Platform Extensions Beyond Base Paper</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <strong className="text-slate-900 font-bold block mb-1">Sensationalism vs. Technical Substance Index (SSTI)</strong>
              Plots articles on a 2D plane: X-axis represents alarmist/hype cues, Y-axis represents technical CVE/PoC/actionable depth.
            </div>
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <strong className="text-slate-900 font-bold block mb-1">Source Credibility Quadrant Matrix</strong>
              Maps outlets across Reporting Diversity (Shannon Entropy), Technical Depth, and Statistical Skew into 4 quadrants.
            </div>
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <strong className="text-slate-900 font-bold block mb-1">Cross-Source Story Convergence & Divergence</strong>
              Measures variance in significance ratings, framing, and alarmist scores when multiple outlets report on the exact same incident.
            </div>
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <strong className="text-slate-900 font-bold block mb-1">Narrative Blind-Spot Detector</strong>
              Flags topics that are severely under-reported (-6% below global baseline) while exposing sensational concentration (+8% above baseline).
            </div>
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <strong className="text-slate-900 font-bold block mb-1">Multi-Language Regional Narrative Gap Analyzer</strong>
              Cross-references Western wire feeds with local Chinese, Russian, German, and Spanish native reporting.
            </div>
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <strong className="text-slate-900 font-bold block mb-1">Interactive "What-If" Bayesian Prior Simulator</strong>
              Empowers analysts to inject synthetic threat observations or adjust Dirichlet priors to observe dynamic posterior belief revisions in real time.
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
