import { ActiveLabClient } from "@/components/ActiveLabClient";

const LAB_SLUGS = [
  "sql-injection",
  "phishing-analysis",
  "password-hash-cracking",
  "network-packet-inspection",
  "cryptography-ciphers",
];

export function generateStaticParams() {
  return LAB_SLUGS.map((slug) => ({ slug }));
}

export default async function LabDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <ActiveLabClient slug={slug} />;
}
