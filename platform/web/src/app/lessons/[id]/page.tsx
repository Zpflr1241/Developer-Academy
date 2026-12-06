import { LessonView } from "@/views/LessonView";

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <LessonView key={id} id={decodeURIComponent(id)} />;
}
