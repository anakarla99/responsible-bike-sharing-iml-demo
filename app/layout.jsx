import "./globals.css";

export const metadata = {
  title: "ResponsibleBikeSharing Risk Demo",
  description: "Industrial Machine Learning demo for P2P bike return-risk scoring.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
