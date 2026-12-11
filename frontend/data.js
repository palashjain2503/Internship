// Seed data for static frontend preview (no backend wired yet)
window.CASE_DATA = {
  title: "Helion Labs: Betting the Farm on Agents",
  subtitle: "A platform dilemma in vertical AI",
  subject: "Technology & Strategy",
  course: "STR-621",
  instructor: "",
  readingTime: "7 min read",
  wordCount: 1080,
  generatedAt: "",
  frameworks: ["Porter's Five Forces", "Platform vs. Pipeline", "Value Chain"],
  sections: [
    {
      heading: "The platform bet",
      body: "Helion Labs built a data platform for industrial maintenance. The product now faces a strategic fork: open the platform to third-party agents, ship first-party agents, or stay focused on reporting. Each path affects margins, speed to market, and competitive defensibility."
    },
    {
      heading: "Competitive pressure",
      body: "Horizontal AI platforms are moving downmarket while niche verticals are launching agent marketplaces. Customer CIOs want workflow ownership and are experimenting with DIY agents that reduce vendor lock-in."
    },
    {
      heading: "Decision stakes",
      body: "The board expects a recommendation on Monday. The CFO wants predictable revenue and lower compliance exposure, while the CTO argues for openness to attract developers and data partners."
    }
  ],
  exhibits: [
    { label: "Exhibit A", title: "Segment revenue mix", kind: "chart" },
    { label: "Exhibit B", title: "Platform adoption curve", kind: "chart" },
    { label: "Exhibit C", title: "Competitive map", kind: "matrix" }
  ],
  sources: [
    { label: "The Information  -  AI Agents 2026", url: "https://theinformation.com/ai-agents-2026" },
    { label: "a16z  -  Vertical Agents", url: "https://a16z.com/vertical-agents" },
    { label: "Helion Labs Q1 2026", url: "https://investor.helionlabs.com/q1-26" }
  ]
};

window.SEED_QUESTIONS = [
  {
    id: "q1",
    kind: "poll",
    multi: false,
    status: "draft",
    prompt: "Which go-to-market path best preserves Helion's bargaining power?",
    options: [
      { id: "a", label: "Open the platform to third-party agents" },
      { id: "b", label: "Build only first-party agents" },
      { id: "c", label: "Hybrid: open core, certify partners" },
      { id: "d", label: "Stay focused on reporting" }
    ]
  },
  {
    id: "q2",
    kind: "open",
    status: "draft",
    prompt: "How do the Five Forces change if Helion opens the platform?",
    placeholder: "Name the forces most impacted and why."
  }
];

window.QR_PATTERN = Array.from({ length: 21 }, (_, i) =>
  Array.from({ length: 21 }, (_, j) =>
    (i % 2 === 0 && j % 3 === 0) || (i % 5 === 0 && j % 2 === 0)
  )
);

