"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Upload, FileText, Image as ImageIcon, AlertCircle, CheckCircle2, Download } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { submitOrder, generateReport } from "@/lib/api";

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
  const [transcriptFile, setTranscriptFile] = useState<File | null>(null);
  const [paymentFile, setPaymentFile] = useState<File | null>(null);
  const [email, setEmail] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isGeneratingPreview, setIsGeneratingPreview] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const handleTranscriptDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type === "application/pdf") {
      setTranscriptFile(file);
      setError(null);
    } else {
      setError("Please upload a PDF file");
    }
  };

  const handlePaymentDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith("image/")) {
      setPaymentFile(file);
      setError(null);
    } else {
      setError("Please upload an image file");
    }
  };

  const handlePreview = async () => {
    if (!transcriptFile) {
      setError("Please upload your transcript first");
      return;
    }

    setIsGeneratingPreview(true);
    setError(null);

    try {
      const blob = await generateReport(transcriptFile);
      downloadBlob(blob, `transcript_report.pdf`);
    } catch (err) {
      console.error("Preview error:", err);
      setError(
        err instanceof Error
          ? err.message
          : "Failed to generate preview. Make sure the backend is running."
      );
    } finally {
      setIsGeneratingPreview(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!transcriptFile || !paymentFile || !email) {
      setError("Please fill all fields");
      return;
    }

    if (!email.includes("@")) {
      setError("Please enter a valid email");
      return;
    }

    setIsSubmitting(true);
    setError(null);
    setSuccess(false);

    try {
      const blob = await submitOrder(transcriptFile, paymentFile, email);
      downloadBlob(blob, `transcript_report.pdf`);
      setSuccess(true);

      setTimeout(() => {
        setTranscriptFile(null);
        setPaymentFile(null);
        setEmail("");
        setSuccess(false);
      }, 5000);
    } catch (err) {
      console.error("Upload error:", err);
      setError(
        err instanceof Error
          ? err.message
          : "Failed to submit. Please check your connection and try again."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section id="upload-section" className="bg-background py-16 sm:py-24">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-4xl">
          {/* Section Header */}
          <div className="mb-12 text-center">
            <h2 className="mb-4 text-balance text-3xl font-bold tracking-tight text-foreground sm:text-4xl lg:text-5xl">
              Get Your Report
            </h2>
            <p className="mx-auto max-w-2xl text-pretty text-lg text-muted-foreground">
              Upload your transcript and payment screenshot to get started
            </p>
          </div>

          <Card className="border bg-card p-8 sm:p-10">
            <form onSubmit={handleSubmit} className="space-y-8">
              {/* Transcript Upload */}
              <div className="space-y-3">
                <Label htmlFor="transcript" className="text-base font-semibold">
                  1. Upload Your Transcript
                </Label>
                <div
                  onDrop={handleTranscriptDrop}
                  onDragOver={(e) => e.preventDefault()}
                  className="relative"
                >
                  <input
                    id="transcript"
                    type="file"
                    accept=".pdf"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) setTranscriptFile(file);
                    }}
                    className="peer sr-only"
                  />
                  <label
                    htmlFor="transcript"
                    className="flex min-h-[200px] cursor-pointer flex-col items-center justify-center gap-3 rounded-lg border-2 border-dashed border-border bg-muted/30 p-8 transition-all hover:border-primary hover:bg-muted/50 peer-focus-visible:ring-2 peer-focus-visible:ring-ring"
                  >
                    {transcriptFile ? (
                      <>
                        <FileText className="h-12 w-12 text-primary" />
                        <div className="text-center">
                          <p className="font-medium text-foreground">
                            {transcriptFile.name}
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

              {/* Payment Upload */}
              <div className="space-y-3">
                <Label htmlFor="payment" className="text-base font-semibold">
                  2. Upload Payment Screenshot
                </Label>
                <div className="rounded-lg bg-muted/30 p-4 text-sm">
                  <p className="mb-2 font-medium text-foreground">
                    Payment Instructions:
                  </p>
                  <div className="space-y-1 text-muted-foreground">
                    <p>• Bank Transfer: [Account Details]</p>
                    <p>• CCP: [CCP Number]</p>
                    <p className="pt-1 text-xs">
                      Amount: 150 MAD • Reference: Your email
                    </p>
                  </div>
                </div>
                <div
                  onDrop={handlePaymentDrop}
                  onDragOver={(e) => e.preventDefault()}
                  className="relative"
                >
                  <input
                    id="payment"
                    type="file"
                    accept="image/*"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) setPaymentFile(file);
                    }}
                    className="peer sr-only"
                  />
                  <label
                    htmlFor="payment"
                    className="flex min-h-[200px] cursor-pointer flex-col items-center justify-center gap-3 rounded-lg border-2 border-dashed border-border bg-muted/30 p-8 transition-all hover:border-primary hover:bg-muted/50 peer-focus-visible:ring-2 peer-focus-visible:ring-ring"
                  >
                    {paymentFile ? (
                      <>
                        <ImageIcon className="h-12 w-12 text-primary" />
                        <div className="text-center">
                          <p className="font-medium text-foreground">
                            {paymentFile.name}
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
                            Drop your payment screenshot here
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

              {/* Email Input */}
              <div className="space-y-3">
                <Label htmlFor="email" className="text-base font-semibold">
                  3. Your Email Address
                </Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="student@aui.ma"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="h-12 text-base"
                  required
                />
                <p className="text-sm text-muted-foreground">
                  We'll send your professional report to this email
                </p>
              </div>

              {/* Success Alert */}
              {success && (
                <Alert className="border-green-500 bg-green-50 text-green-900 dark:bg-green-950 dark:text-green-100">
                  <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                  <AlertDescription>
                    Success! You will receive your professional report within 24 hours.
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
                  type="button"
                  size="lg"
                  variant="outline"
                  className="h-12 flex-1 gap-2 text-base"
                  disabled={isGeneratingPreview || !transcriptFile}
                  onClick={handlePreview}
                >
                  <Download className="h-5 w-5" />
                  {isGeneratingPreview ? "Generating..." : "Free Preview"}
                </Button>
                <Button
                  type="submit"
                  size="lg"
                  className="h-12 flex-1 text-base"
                  disabled={isSubmitting}
                >
                  {isSubmitting ? "Processing..." : "Submit & Get Report"}
                </Button>
              </div>

              <p className="text-center text-xs text-muted-foreground">
                By submitting, you agree to our terms. Your data will be deleted
                after 24 hours.
              </p>
            </form>
          </Card>
        </div>
      </div>
    </section>
  );
}
