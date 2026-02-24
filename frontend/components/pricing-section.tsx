"use client";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Check, Sparkles } from "lucide-react";

const features = [
  "GPA trend analysis with interactive charts",
  "Grade distribution visualization",
  "Academic insights and projections",
  "Professional formatting for applications",
  "24-hour delivery guarantee",
  "Secure processing with automatic deletion",
];

export function PricingSection() {
  const handleGetStarted = () => {
    const uploadSection = document.getElementById("upload-section");
    uploadSection?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <section className="bg-muted/30 py-16 sm:py-24">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-4xl">
          {/* Section Header */}
          <div className="mb-12 text-center">
            <h2 className="mb-4 text-balance text-3xl font-bold tracking-tight text-foreground sm:text-4xl lg:text-5xl">
              Simple, Transparent Pricing
            </h2>
            <p className="mx-auto max-w-2xl text-pretty text-lg text-muted-foreground">
              One-time payment, professional results
            </p>
          </div>

          {/* Pricing Card */}
          <Card className="relative overflow-hidden border-2 border-primary/20 bg-card p-8 sm:p-10">
            {/* Badge */}
            <div className="absolute right-6 top-6">
              <div className="flex items-center gap-1 rounded-full bg-primary/10 px-3 py-1 text-xs font-semibold text-primary">
                <Sparkles className="h-3 w-3" />
                Popular
              </div>
            </div>

            <div className="mb-8">
              <h3 className="mb-2 text-2xl font-semibold text-card-foreground">
                Professional Report
              </h3>
              <div className="flex items-baseline gap-2">
                <span className="text-5xl font-bold text-foreground">150</span>
                <span className="text-2xl font-semibold text-muted-foreground">
                  MAD
                </span>
              </div>
              <p className="mt-2 text-sm text-muted-foreground">
                One-time payment • Delivered within 24 hours
              </p>
            </div>

            {/* Features List */}
            <div className="mb-8 space-y-3">
              <p className="mb-4 font-semibold text-card-foreground">
                What you get:
              </p>
              {features.map((feature, index) => (
                <div key={index} className="flex items-start gap-3">
                  <div className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-primary/10">
                    <Check className="h-3.5 w-3.5 text-primary" />
                  </div>
                  <span className="text-muted-foreground">{feature}</span>
                </div>
              ))}
            </div>

            {/* CTA Button */}
            <Button
              size="lg"
              className="h-12 w-full text-base"
              onClick={handleGetStarted}
            >
              Get Started Now
            </Button>

            {/* Trust Badge */}
            <p className="mt-6 text-center text-sm text-muted-foreground">
              ✓ Your data is automatically deleted after 24 hours
            </p>
          </Card>
        </div>
      </div>
    </section>
  );
}
