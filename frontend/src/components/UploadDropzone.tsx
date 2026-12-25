import { useRef, useState, type DragEvent } from "react";

interface UploadDropzoneProps {
  hasContract: boolean;
  isUploading: boolean;
  uploadError: string | null;
  onFileSelected: (file: File) => void;
}

export function UploadDropzone({
  hasContract,
  isUploading,
  uploadError,
  onFileSelected,
}: UploadDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleDrop = (e: DragEvent<HTMLElement>) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) onFileSelected(file);
  };

  return (
    <section
      aria-label="Upload contract PDF"
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      className={`bg-light-surface-container-lowest border border-dashed rounded-md p-4 flex flex-col items-center text-center gap-2.5 transition-colors ${
        isDragging ? "border-light-primary bg-light-surface-container" : "border-light-outline"
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,application/pdf"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) onFileSelected(file);
          e.target.value = "";
        }}
      />
      <span className="inline-flex items-center justify-center w-10 h-10 rounded-full bg-light-surface-container text-light-primary">
        <span className="material-symbols-outlined text-xl" aria-hidden="true">
          upload_file
        </span>
      </span>
      <div className="flex flex-col gap-0.5">
        <p className="font-label text-sm font-bold text-light-on-surface">
          Drop a commercial agreement PDF
        </p>
        <p className="font-body text-xs text-light-on-surface-variant">
          Text-based English PDFs (MSA, SOW, NDA)
        </p>
      </div>
      <button
        type="button"
        disabled={isUploading}
        onClick={() => inputRef.current?.click()}
        className="inline-flex items-center justify-center gap-1.5 bg-light-surface-container-lowest text-light-on-surface border border-light-outline-variant px-3.5 py-1.5 rounded font-label text-xs font-bold transition-colors hover:bg-light-surface-container-low disabled:opacity-50 cursor-pointer"
      >
        {isUploading ? "Indexing PDF..." : hasContract ? "Replace PDF" : "Choose PDF"}
      </button>
      {uploadError && (
        <p className="text-xs text-light-error font-medium mt-1" role="alert">
          {uploadError}
        </p>
      )}
    </section>
  );
}
