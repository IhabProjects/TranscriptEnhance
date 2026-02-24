"use client";

import { Button } from "@/components/ui/button";
import { Upload, FileText, Sparkles } from "lucide-react";

export function HeroSection() {
  const handleUpload = () => {
    const uploadSection = document.getElementById("upload-section");
    uploadSection?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <section className="relative overflow-hidden bg-background pt-20 pb-16 sm:pt-32 sm:pb-24">
      <div className="absolute inset-0 bg-[linear-gradient(to_right,#8080800a_1px,transparent_1px),linear-gradient(to_bottom,#8080800a_1px,transparent_1px)] bg-[size:24px_24px]" />
      
      <div className="container relative mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-4xl text-center">
          {/* Badge */}
          <div className="mb-8 inline-flex items-center gap-2 rounded-full bg-primary/10 px-4 py-2 text-sm font-medium text-primary">
            <Sparkles className="h-4 w-4" />
            Made by AUI students, for AUI students
          </div>

          {/* Main Headline */}
          <h1 className="mb-6 text-balance text-5xl font-bold tracking-tight text-foreground sm:text-6xl lg:text-7xl">
            Transform Your AUI Transcript in{" "}
            <span className="text-primary">30 Seconds</span>
          </h1>

          {/* Subheadline */}
          <p className="mx-auto mb-10 max-w-2xl text-pretty text-lg text-muted-foreground sm:text-xl">
            Turn your plain university transcript into a beautiful, professional PDF report with GPA trends, grade analytics, and insights — perfect for job applications.
          </p>

          {/* CTA Buttons */}
          <div className="flex flex-col items-center justify-center gap-4 sm:flex-row">
            <Button
              size="lg"
              className="h-12 w-full gap-2 text-base sm:w-auto sm:px-8"
              onClick={handleUpload}
            >
              <Upload className="h-5 w-5" />
              Upload Transcript
            </Button>
            <Button
              size="lg"
              variant="outline"
              className="h-12 w-full gap-2 text-base sm:w-auto sm:px-8"
            >
              <FileText className="h-5 w-5" />
              See Sample Report
            </Button>
          </div>

          {/* Trust Signal */}
          <p className="mt-8 text-sm text-muted-foreground">
            ✓ Secure processing • ✓ Data deleted after 24h • ✓ 150 MAD only
          </p>
        </div>
      </div>
    </section>
  );
}
