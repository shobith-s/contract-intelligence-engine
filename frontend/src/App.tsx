import { useState } from "react";
import { askContract, uploadContract } from "./api/client";
import { AnswerCard } from "./components/AnswerCard";
import { ContractMetadataCard } from "./components/ContractMetadataCard";
import { EmptyWorkspaceState } from "./components/EmptyWorkspaceState";
import { QuestionBar } from "./components/QuestionBar";
import { QuickQuestionsGrid } from "./components/QuickQuestionsGrid";
import { RefusalCard } from "./components/RefusalCard";
import { SidebarHeader } from "./components/SidebarHeader";
import { TelemetryCard } from "./components/TelemetryCard";
import { UploadDropzone } from "./components/UploadDropzone";
import { CORE_QUESTIONS } from "./data/coreQuestions";
import type { CoreQuestion, QueryResponse, UploadResponse } from "./types/contract";

export function App() {
  const [contract, setContract] = useState<UploadResponse | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const [question, setQuestion] = useState("");
  const [activeTopic, setActiveTopic] = useState<string | null>(null);
  const [isAsking, setIsAsking] = useState(false);
  const [askError, setAskError] = useState<string | null>(null);

  const [history, setHistory] = useState<QueryResponse[]>([]);
  const [checkedTopics, setCheckedTopics] = useState<Set<string>>(new Set());

  const handleUpload = async (file: File) => {
    setIsUploading(true);
    setUploadError(null);
    try {
      const uploaded = await uploadContract(file);
      setContract(uploaded);
      setHistory([]);
      setCheckedTopics(new Set());
      setActiveTopic(null);
      setQuestion("");
      setAskError(null);
    } catch (err) {
      setUploadError(err instanceof Error ? err.message : "Failed to upload PDF.");
    } finally {
      setIsUploading(false);
    }
  };

  const runQuery = async (text: string, topic: string | null) => {
    if (!contract) return;
    setIsAsking(true);
    setAskError(null);
    try {
      const result = await askContract(contract.contract_id, text);
      setHistory((prev) => [result, ...prev]);
      if (topic) {
        setCheckedTopics((prev) => new Set(prev).add(topic));
      }
    } catch (err) {
      setAskError(err instanceof Error ? err.message : "Failed to query contract.");
    } finally {
      setIsAsking(false);
    }
  };

  const handleSelectCoreQuestion = (item: CoreQuestion) => {
    setActiveTopic(item.topic);
    setQuestion(item.question);
    void runQuery(item.question, item.topic);
  };

  const lastLatencyMs = history[0]?.latency_ms ?? null;

  return (
    <div className="min-h-screen grid grid-cols-1 lg:grid-cols-[380px_1fr]">
      <aside className="bg-light-surface-container-low border-r border-light-outline-variant p-6 flex flex-col justify-between gap-6">
        <div className="flex flex-col gap-5">
          <SidebarHeader />
          <UploadDropzone
            hasContract={contract !== null}
            isUploading={isUploading}
            uploadError={uploadError}
            onFileSelected={handleUpload}
          />
          <ContractMetadataCard contract={contract} />
          <QuickQuestionsGrid
            questions={CORE_QUESTIONS}
            activeTopic={activeTopic}
            disabled={contract === null || isAsking}
            onSelect={handleSelectCoreQuestion}
          />
        </div>

        <TelemetryCard
          lastLatencyMs={lastLatencyMs}
          checkedCount={checkedTopics.size}
          totalCoreQuestions={CORE_QUESTIONS.length}
        />
      </aside>

      <main className="p-6 lg:p-10 flex flex-col gap-6 max-w-4xl w-full">
        <QuestionBar
          question={question}
          disabled={contract === null}
          isAsking={isAsking}
          onChange={(val) => {
            setQuestion(val);
            setActiveTopic(null);
          }}
          onSubmit={() => void runQuery(question.trim(), activeTopic)}
        />

        {askError && (
          <div
            role="alert"
            className="bg-light-error-container text-light-on-error-container rounded-md px-4 py-3 text-sm font-medium"
          >
            {askError}
          </div>
        )}

        {history.length === 0 ? (
          <EmptyWorkspaceState hasContract={contract !== null} />
        ) : (
          <div className="flex flex-col gap-4">
            {history.map((item, idx) =>
              item.is_not_found ? (
                <RefusalCard
                  key={`${item.question}-${idx}`}
                  question={item.question}
                  answer={item.answer}
                  latencyMs={item.latency_ms}
                />
              ) : (
                <AnswerCard key={`${item.question}-${idx}`} response={item} />
              ),
            )}
          </div>
        )}
      </main>
    </div>
  );
}
