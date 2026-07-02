import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ZeroHarm AI",
  description: "Industrial safety intelligence for zero-harm operations.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
