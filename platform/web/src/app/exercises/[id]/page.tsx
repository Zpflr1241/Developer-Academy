import { ExerciseView } from "@/views/ExerciseView";

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <ExerciseView key={id} id={decodeURIComponent(id)} />;
}
