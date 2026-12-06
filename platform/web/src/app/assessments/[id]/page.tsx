import { AssessmentView } from "@/views/AssessmentView";

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <AssessmentView key={id} id={decodeURIComponent(id)} />;
}
