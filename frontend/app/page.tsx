import { Header } from "@/components/header";
import { HeroSection } from "@/components/hero-section";
import { ComparisonSection } from "@/components/comparison-section";
import { HowItWorks } from "@/components/how-it-works";
import { PricingSection } from "@/components/pricing-section";
import { UploadSection } from "@/components/upload-section";
import { Footer } from "@/components/footer";

export default function Home() {
  return (
    <div className="min-h-screen font-sans">
      <Header />
      <main>
        <HeroSection />
        <ComparisonSection />
        <HowItWorks />
        <PricingSection />
        <UploadSection />
      </main>
      <Footer />
    </div>
  );
}
