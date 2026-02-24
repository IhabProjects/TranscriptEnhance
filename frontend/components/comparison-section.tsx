"use client";

import { Card } from "@/components/ui/card";
import { ArrowRight, X, Check } from "lucide-react";

export function ComparisonSection() {
  return (
    <section className="bg-muted/30 py-16 sm:py-24">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-6xl">
          {/* Section Header */}
          <div className="mb-12 text-center">
            <h2 className="mb-4 text-balance text-3xl font-bold tracking-tight text-foreground sm:text-4xl lg:text-5xl">
              From This to <span className="text-primary">That</span>
            </h2>
            <p className="mx-auto max-w-2xl text-pretty text-lg text-muted-foreground">
              See how we transform your plain official transcript into a professional report
            </p>
          </div>

          {/* Comparison Cards */}
          <div className="grid gap-8 lg:grid-cols-2 lg:gap-12">
            {/* Before Card */}
            <Card className="relative overflow-hidden border-2 border-destructive/20 bg-card p-6 sm:p-8">
              <div className="mb-4 flex items-center gap-2">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-destructive/10">
                  <X className="h-5 w-5 text-destructive" />
                </div>
                <h3 className="text-xl font-semibold text-card-foreground">
                  Official Transcript
                </h3>
              </div>

              <div className="space-y-3 text-sm text-muted-foreground">
                <div className="flex items-start gap-2">
                  <X className="mt-0.5 h-4 w-4 shrink-0 text-destructive/60" />
                  <span>Plain text with no visual hierarchy</span>
                </div>
                <div className="flex items-start gap-2">
                  <X className="mt-0.5 h-4 w-4 shrink-0 text-destructive/60" />
                  <span>No charts or visualizations</span>
                </div>
                <div className="flex items-start gap-2">
                  <X className="mt-0.5 h-4 w-4 shrink-0 text-destructive/60" />
                  <span>Hard to identify trends and patterns</span>
                </div>
                <div className="flex items-start gap-2">
                  <X className="mt-0.5 h-4 w-4 shrink-0 text-destructive/60" />
                  <span>Unprofessional for applications</span>
                </div>
                <div className="flex items-start gap-2">
                  <X className="mt-0.5 h-4 w-4 shrink-0 text-destructive/60" />
                  <span>No insights or analysis</span>
                </div>
              </div>

              {/* Mock transcript preview */}
              <div className="mt-6 rounded-lg bg-muted p-4 font-mono text-xs opacity-60">
                <div>STUDENT ID: 162543</div>
                <div>MAJOR: COMPUTER SCIENCE</div>
                <div className="mt-2">FALL 2024</div>
                <div>CSC1401 Computer Programming A- 4.00</div>
                <div>MTH1301 Calculus I B+ 4.00</div>
                <div>...</div>
              </div>
            </Card>

            {/* After Card */}
            <Card className="relative overflow-hidden border-2 border-primary/20 bg-card p-6 sm:p-8">
              <div className="mb-4 flex items-center gap-2">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10">
                  <Check className="h-5 w-5 text-primary" />
                </div>
                <h3 className="text-xl font-semibold text-card-foreground">
                  Enhanced Report
                </h3>
              </div>

              <div className="space-y-3 text-sm text-muted-foreground">
                <div className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                  <span>Beautiful charts and visualizations</span>
                </div>
                <div className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                  <span>GPA trend analysis over time</span>
                </div>
                <div className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                  <span>Grade distribution breakdown</span>
                </div>
                <div className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                  <span>Professional formatting</span>
                </div>
                <div className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                  <span>Academic insights & projections</span>
                </div>
              </div>

              {/* Mock enhanced preview */}
              <div className="mt-6 rounded-lg bg-primary/5 p-4 text-xs">
                <div className="mb-2 text-sm font-semibold text-primary">
                  📊 Your Academic Journey
                </div>
                <div className="h-20 w-full rounded bg-primary/10"></div>
                <div className="mt-2 text-xs text-muted-foreground">
                  GPA Trend • Grade Distribution • Dean's List
                </div>
              </div>
            </Card>
          </div>

          {/* Arrow connector (hidden on mobile) */}
          <div className="mt-8 flex justify-center lg:hidden">
            <ArrowRight className="h-8 w-8 text-primary" />
          </div>
        </div>
      </div>
    </section>
  );
}
