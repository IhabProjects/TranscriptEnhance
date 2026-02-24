# TranscriptEnhance Frontend

A modern landing page for TranscriptEnhance - transforming AUI university transcripts into beautiful PDF reports.

## Features

- Modern, professional design with responsive layouts
- Drag-and-drop file uploads for transcripts and payment screenshots
- Real-time form validation
- API integration with FastAPI backend
- Custom logo and branding
- TypeScript for type safety

## Getting Started

### Prerequisites

- Node.js 18+ and pnpm
- Backend API running (see backend documentation)

### Installation

1. Install dependencies:
```bash
pnpm install
```

2. Create environment file:
```bash
cp .env.example .env.local
```

3. Update the backend API URL in `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Run the development server:
```bash
pnpm dev
```

5. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
app/
├── layout.tsx          # Root layout with metadata
├── page.tsx            # Main landing page
└── globals.css         # Global styles with custom theme

components/
├── header.tsx          # Sticky navigation header
├── hero-section.tsx    # Hero with headline and CTAs
├── comparison-section.tsx  # Before/after showcase
├── how-it-works.tsx    # 3-step process explanation
├── pricing-section.tsx # Pricing details and benefits
├── upload-section.tsx  # File upload form
├── footer.tsx          # Footer with links
└── logo-icon.tsx       # Custom SVG logo

lib/
├── types.ts            # TypeScript interfaces
├── api.ts              # API client functions
└── utils.ts            # Utility functions
```

## API Integration

The frontend connects to these backend endpoints:

- `POST /extract` - Extract transcript data as JSON
- `POST /generate-report` - Generate PDF report
- `POST /submit-order` - Submit complete order with payment
- `GET /health` - Health check

See `lib/api.ts` for implementation details.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API base URL | `http://localhost:8000` |

## Customization

### Colors

Edit theme colors in `app/globals.css`:
```css
:root {
  --primary: oklch(0.45 0.15 250);  /* Brand blue */
  --accent: oklch(0.48 0.18 200);   /* Accent teal */
  /* ... other tokens */
}
```

### Logo

Update the custom SVG logo in `components/logo-icon.tsx`.

### Payment Details

Update bank/CCP details in `components/upload-section.tsx` line 158.

## Deployment

### Vercel (Recommended)

1. Push to GitHub
2. Import to Vercel
3. Add environment variable: `NEXT_PUBLIC_API_URL`
4. Deploy

### Other Platforms

Build the production bundle:
```bash
pnpm build
pnpm start
```

## Technologies

- Next.js 16 with App Router
- React 19 with TypeScript
- Tailwind CSS v4
- shadcn/ui components
- Radix UI primitives

## License

Built with love for AUI students.
