"use client";

import { Button } from "@/components/ui/button";
import { LogoIcon, LogoText } from "@/components/logo-icon";

export function Header() {
  const handleGetStarted = () => {
    const uploadSection = document.getElementById("upload-section");
    uploadSection?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto flex h-16 items-center justify-between px-4 sm:px-6 lg:px-8">
        {/* Logo */}
        <div className="flex items-center gap-2">
          <LogoIcon size={36} />
          <LogoText className="text-lg font-semibold text-foreground" />
        </div>

        {/* CTA Button */}
        <Button onClick={handleGetStarted} size="sm" className="gap-2">
          Get Started
        </Button>
      </div>
    </header>
  );
}
