"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Upload, FileText, Download, AlertCircle, CheckCircle2 } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { generateReport, extractTranscript } from "@/lib/api";

function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export function UploadSection() {
  const [file, setFile] = useState<File | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isExtracting, setIsExtracting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const dropped = e.dataTransfer.files[0];
    if (dropped && dropped.type === "application/pdf") {
      setFile(dropped);
      setError(null);
      setSuccess(false);
    } else {
      setError("Please upload a PDF file");
    }
  };

  const handleGenerateReport = async () => {
    if (!file) {
      setError("Please upload your transcript first");
      return;
    }

    setIsGenerating(true);
    setError(null);
    setSuccess(false);

    try {
      const blob = await generateReport(file);
      downloadBlob(blob, "transcript_report.pdf");
      setSuccess(true);
    } catch (err) {
      console.error("Report generation error:", err);
      setError(
        err instanceof Error
          ? err.message
          : "Failed to generate report. Make sure the backend is running."
      );
    } finally {
      setIsGenerating(false);
    }
  };

  const handleExtractJSON = async () => {
    if (!file) {
      setError("Please upload your transcript first");
      return;
    }

    setIsExtracting(true);
    setError(null);
    setSuccess(false);

    try {
      const data = await extractTranscript(file);
      const blob = new Blob([JSON.stringify(data, null, 2)], {
        type: "application/json",
      });
      downloadBlob(blob, "transcript_data.json");
      setSuccess(true);
    } catch (err) {
      console.error("Extraction error:", err);
      setError(
        err instanceof Error
          ? err.message
          : "Failed to extract data. Make sure the backend is running."
      );
    } finally {
      setIsExtracting(false);
    }
  };

  const busy = isGenerating || isExtracting;

  return (
    <section id="upload-section" className="bg-background py-16 sm:py-24">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-3xl">
          {/* Section Header */}
          <div className="mb-12 text-center">
            <h2 className="mb-4 text-balance text-3xl font-bold tracking-tight text-foreground sm:text-4xl lg:text-5xl">
              Get Your Report
            </h2>
            <p className="mx-auto max-w-2xl text-pretty text-lg text-muted-foreground">
              Upload your AUI transcript and download your enhanced report instantly
            </p>
          </div>

          <Card className="border bg-card p-8 sm:p-10">
            <div className="space-y-8">
              {/* Transcript Upload */}
              <div className="space-y-3">
                <Label htmlFor="transcript" className="text-base font-semibold">
                  Upload Your Transcript
                </Label>
                <div
                  onDrop={handleDrop}
                  onDragOver={(e) => e.preventDefault()}
                  className="relative"
                >
                  <input
                    id="transcript"
                    type="file"
                    accept=".pdf"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) {
                        setFile(f);
                        setError(null);
                        setSuccess(false);
                      }
                    }}
                    className="peer sr-only"
                  />
                  <label
                    htmlFor="transcript"
                    className="flex min-h-[200px] cursor-pointer flex-col items-center justify-center gap-3 rounded-lg border-2 border-dashed border-border bg-muted/30 p-8 transition-all hover:border-primary hover:bg-muted/50 peer-focus-visible:ring-2 peer-focus-visible:ring-ring"
                  >
                    {file ? (
                      <>
                        <FileText className="h-12 w-12 text-primary" />
                        <div className="text-center">
                          <p className="font-medium text-foreground">
                            {file.name}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            Click to change file
                          </p>
                        </div>
                      </>
                    ) : (
                      <>
                        <Upload className="h-12 w-12 text-muted-foreground" />
                        <div className="text-center">
                          <p className="font-medium text-foreground">
                            Drop your transcript PDF here
                          </p>
                          <p className="text-sm text-muted-foreground">
                            or click to browse
                          </p>
                        </div>
                      </>
                    )}
                  </label>
                </div>
              </div>

              {/* Success Alert */}
              {success && (
                <Alert className="border-green-500 bg-green-50 text-green-900 dark:bg-green-950 dark:text-green-100">
                  <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                  <AlertDescription>
                    Download started! Check your downloads folder.
                  </AlertDescription>
                </Alert>
              )}

              {/* Error Alert */}
              {error && (
                <Alert variant="destructive">
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}

              {/* Action Buttons */}
              <div className="flex flex-col gap-3 sm:flex-row">
                <Button
                  size="lg"
                  className="h-12 flex-1 gap-2 text-base"
                  disabled={busy || !file}
                  onClick={handleGenerateReport}
                >
                  <Download className="h-5 w-5" />
                  {isGenerating ? "Generating..." : "Download PDF Report"}
                </Button>
                <Button
                  size="lg"
                  variant="outline"
                  className="h-12 flex-1 gap-2 text-base"
                  disabled={busy || !file}
                  onClick={handleExtractJSON}
                >
                  <FileText className="h-5 w-5" />
                  {isExtracting ? "Extracting..." : "Download JSON Data"}
                </Button>
              </div>

              <p className="text-center text-xs text-muted-foreground">
                Your transcript is processed locally and never stored on our servers.
              </p>
            </div>
          </Card>
        </div>
      </div>
    </section>
  );
}
