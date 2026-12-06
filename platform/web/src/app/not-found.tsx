import Link from "next/link";

export default function NotFound() {
  return (
    <div className="mx-auto max-w-[760px] py-10">
      <h1 className="text-2xl font-bold">페이지를 찾을 수 없다</h1>
      <p className="mt-2 text-muted">주소가 올바른지 확인한다.</p>
      <Link href="/" className="mt-4 inline-block text-accent hover:underline">
        대시보드로 이동
      </Link>
    </div>
  );
}
