import type { CoreQuestion } from "../types/contract";

export const CORE_QUESTIONS: CoreQuestion[] = [
  { topic: "Parties", question: "Who are the parties to this agreement?" },
  { topic: "Effective Date", question: "When does the agreement take effect?" },
  { topic: "Expiration", question: "When does the agreement expire?" },
  {
    topic: "Auto-Renewal",
    question: "Does the agreement renew automatically, and on what terms?",
  },
  {
    topic: "Termination",
    question: "How can either party terminate this agreement?",
  },
  { topic: "Liability Cap", question: "What is the limit or cap on liability?" },
  {
    topic: "Exceptions",
    question: "What are the exceptions to the liability cap?",
  },
  { topic: "Governing Law", question: "Which law governs the agreement?" },
  {
    topic: "Assignment",
    question: "Can the agreement be assigned to another company?",
  },
  {
    topic: "Non-Compete",
    question: "Is there a non-compete or exclusivity obligation?",
  },
];
