"use client";

import { api } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { Badge, ErrorBox, KeyValue, Loading, Notice } from "./ui";

/** 실행 환경 상태(/api/health). Docker를 쓸 수 없으면 경고한다. */
export function HealthPanel({ compact }: { compact?: boolean }) {
  const { data, error, loading, reload } = useApi("health", api.health);
  if (loading) return <Loading label="실행 환경 확인 중" />;
  if (error) return <ErrorBox title="실행 환경 상태를 확인하지 못했다" error={error} onRetry={reload} />;
  if (!data) return null;
  const r = data.runner;
  const images = Object.entries(r.images ?? {});
  return (
    <div data-testid="health-panel">
      {!r.available ? (
        <Notice tone="warning" title="실행 환경(Docker)을 사용할 수 없다">
          코드 실행과 채점이 동작하지 않는다. Docker Desktop이 실행 중인지 확인한 뒤 새로 고친다. 강의 열람, 퀴즈, 평가는 그대로 사용할 수 있다.
        </Notice>
      ) : !r.isolated ? (
        <Notice tone="warning" title="격리되지 않은 실행 모드">
          현재 실행 모드({r.mode ?? "알 수 없음"})는 컨테이너 격리를 쓰지 않는다. 신뢰할 수 있는 코드만 실행한다.
        </Notice>
      ) : null}
      {r.error ? (
        <Notice tone="warning" title="실행 환경 오류">
          {r.error}
        </Notice>
      ) : null}
      {r.warning ? (
        <Notice tone="warning" title="실행 환경 경고">
          {r.warning}
        </Notice>
      ) : null}
      {data.content.load_errors > 0 ? (
        <Notice tone="warning" title={`콘텐츠 불러오기 오류 ${data.content.load_errors}건`}>
          일부 콘텐츠를 읽지 못했다. 서버 로그를 확인한다.
        </Notice>
      ) : null}
      <KeyValue
        items={[
          [
            "실행 환경",
            <span key="r" className="inline-flex flex-wrap items-center gap-1.5">
              <Badge tone={r.available ? "success" : "warning"}>{r.available ? "사용 가능" : "사용 불가"}</Badge>
              <span className="text-muted">{r.mode ?? "-"}</span>
              {r.docker ? <span className="text-xs text-subtle">Docker {r.docker}</span> : null}
              {r.isolated ? <Badge tone="neutral">격리됨</Badge> : null}
            </span>,
          ],
          [
            "실행 이미지",
            images.length ? (
              <span key="i" className="inline-flex flex-wrap gap-1.5">
                {images.map(([k, ok]) => (
                  <Badge key={k} tone={ok ? "success" : "warning"}>
                    {k} {ok ? "준비됨" : "없음"}
                  </Badge>
                ))}
              </span>
            ) : (
              "-"
            ),
          ],
          ...(compact
            ? []
            : ([
                ["서버 버전", data.version],
                [
                  "콘텐츠",
                  `단원 ${data.content.units_available}/${data.content.units_planned}, 강의 ${data.content.lessons}, 문제 ${data.content.exercises}/${data.content.exercises_planned}`,
                ],
              ] as [string, string][])),
        ]}
      />
    </div>
  );
}
