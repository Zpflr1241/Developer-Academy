// 선수 학습 관계 그래프 계산 (단위 테스트 대상).

export type Edge = { from: string; to: string };
export type Relation = "selected" | "prerequisite" | "prerequisite-indirect" | "successor" | "successor-indirect" | "none";

/** 각 노드의 깊이(선수 단원 사슬의 최대 길이). 순환이 있어도 멈춘다. */
export function computeLevels(ids: string[], edges: Edge[]): Map<string, number> {
  const prereqs = new Map<string, string[]>();
  for (const id of ids) prereqs.set(id, []);
  for (const e of edges) {
    if (prereqs.has(e.to) && prereqs.has(e.from)) prereqs.get(e.to)!.push(e.from);
  }
  const level = new Map<string, number>();
  const visiting = new Set<string>();
  const visit = (id: string): number => {
    const known = level.get(id);
    if (known !== undefined) return known;
    if (visiting.has(id)) return 0;
    visiting.add(id);
    let lv = 0;
    for (const p of prereqs.get(id) ?? []) lv = Math.max(lv, visit(p) + 1);
    visiting.delete(id);
    level.set(id, lv);
    return lv;
  };
  for (const id of ids) visit(id);
  return level;
}

function walk(start: string, adj: Map<string, string[]>): Map<string, number> {
  // BFS 거리: 1이면 직접 연결
  const dist = new Map<string, number>();
  const queue: string[] = [start];
  dist.set(start, 0);
  while (queue.length) {
    const cur = queue.shift()!;
    for (const n of adj.get(cur) ?? []) {
      if (!dist.has(n)) {
        dist.set(n, dist.get(cur)! + 1);
        queue.push(n);
      }
    }
  }
  dist.delete(start);
  return dist;
}

/** 선택한 단원 기준으로 모든 단원의 관계를 구한다. */
export function relationsFor(selected: string | null, edges: Edge[]): Map<string, Relation> {
  const result = new Map<string, Relation>();
  if (!selected) return result;
  const up = new Map<string, string[]>();
  const down = new Map<string, string[]>();
  for (const e of edges) {
    if (!up.has(e.to)) up.set(e.to, []);
    up.get(e.to)!.push(e.from);
    if (!down.has(e.from)) down.set(e.from, []);
    down.get(e.from)!.push(e.to);
  }
  for (const [id, d] of walk(selected, down)) result.set(id, d === 1 ? "successor" : "successor-indirect");
  for (const [id, d] of walk(selected, up)) result.set(id, d === 1 ? "prerequisite" : "prerequisite-indirect");
  result.set(selected, "selected");
  return result;
}

export const RELATION_LABEL: Record<Relation, string> = {
  selected: "선택한 단원",
  prerequisite: "직접 선수",
  "prerequisite-indirect": "간접 선수",
  successor: "직접 후속",
  "successor-indirect": "간접 후속",
  none: "",
};
