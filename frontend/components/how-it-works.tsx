"use client";

import { Card } from "@/components/ui/card";
import { Upload, Sparkles, Download } from "lucide-react";

const steps = [
  {
    number: "01",
    icon: Upload,
    title: "Upload Transcript",
    description: "Drag and drop your AUI transcript PDF or click to browse from your device.",
  },
  {
    number: "02",
    icon: Sparkles,
    title: "Instant Processing",
    description: "Our engine parses your transcript, calculates GPAs, and generates charts automatically.",
  },
  {
    number: "03",
    icon: Download,
    title: "Download Report",
    description: "Get your professional PDF report instantly with GPA trends, analytics, and insights.",
  },
];

export function HowItWorks() {
  return (
    <section className="bg-background py-16 sm:py-24">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-6xl">
          {/* Section Header */}
          <div className="mb-16 text-center">
            <h2 className="mb-4 text-balance text-3xl font-bold tracking-tight text-foreground sm:text-4xl lg:text-5xl">
              How It Works
            </h2>
            <p className="mx-auto max-w-2xl text-pretty text-lg text-muted-foreground">
              Get your professional report in three simple steps
            </p>
          </div>

          {/* Steps Grid */}
          <div className="grid gap-8 md:grid-cols-3">
            {steps.map((step, index) => (
              <Card
                key={index}
                className="relative overflow-hidden border bg-card p-8 transition-all hover:shadow-lg"
              >
                {/* Step Number */}
                <div className="absolute right-4 top-4 text-6xl font-bold text-muted/20">
                  {step.number}
                </div>

                {/* Icon */}
                <div className="relative mb-6 flex h-14 w-14 items-center justify-center rounded-xl bg-primary/10">
                  <step.icon className="h-7 w-7 text-primary" />
                </div>

                {/* Content */}
                <h3 className="mb-3 text-xl font-semibold text-card-foreground">
                  {step.title}
                </h3>
                <p className="text-pretty text-muted-foreground">
                  {step.description}
                </p>

                {/* Connector Line (hidden on last item and mobile) */}
                {index < steps.length - 1 && (
                  <div className="absolute -right-4 top-1/2 hidden h-0.5 w-8 bg-border md:block" />
                )}
              </Card>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
