import type { QueryResponse, UploadResponse } from "../types/contract";

export async function uploadContract(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch("/contracts/upload", {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: "Upload failed." }));
    throw new Error(err.detail || "Upload failed.");
  }
  return response.json() as Promise<UploadResponse>;
}

export async function askContract(
  contractId: string,
  question: string,
): Promise<QueryResponse> {
  const response = await fetch(`/contracts/${encodeURIComponent(contractId)}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: "Query failed." }));
    throw new Error(err.detail || "Query failed.");
  }
  return response.json() as Promise<QueryResponse>;
}
