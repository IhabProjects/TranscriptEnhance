import { MessageCircle, Shield, FileText } from "lucide-react";
import Link from "next/link";

export function Footer() {
  return (
    <footer className="border-t bg-muted/30">
      <div className="container mx-auto px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-4">
          {/* Brand */}
          <div className="lg:col-span-2">
            <h3 className="mb-3 text-xl font-bold text-foreground">
              TranscriptEnhance
            </h3>
            <p className="mb-4 max-w-md text-pretty text-sm text-muted-foreground">
              Transform your AUI transcript into a professional PDF report with charts, analytics, and insights. Made by students, for students.
            </p>
            <p className="text-sm font-medium text-foreground">
              Built with ❤️ for AUI students
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="mb-3 font-semibold text-foreground">Quick Links</h4>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <Link
                  href="#"
                  className="inline-flex items-center gap-2 transition-colors hover:text-foreground"
                >
                  <FileText className="h-4 w-4" />
                  Sample Report
                </Link>
              </li>
              <li>
                <Link
                  href="#"
                  className="inline-flex items-center gap-2 transition-colors hover:text-foreground"
                >
                  <Shield className="h-4 w-4" />
                  Privacy Policy
                </Link>
              </li>
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h4 className="mb-3 font-semibold text-foreground">Contact</h4>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <a
                  href="https://wa.me/212600000000"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 transition-colors hover:text-foreground"
                >
                  <MessageCircle className="h-4 w-4" />
                  WhatsApp Support
                </a>
              </li>
              <li className="text-xs">Available 9 AM - 9 PM</li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="mt-8 border-t pt-8 text-center text-sm text-muted-foreground">
          <p>
            © {new Date().getFullYear()} TranscriptEnhance. All rights reserved.
          </p>
          <p className="mt-2 text-xs">
            ✓ Secure Processing • ✓ Data Deleted After 24h • ✓ Student-Made
          </p>
        </div>
      </div>
    </footer>
  );
}
