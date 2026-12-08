## 오답 1: 계수기를 일반 +로 더한다 (M1)

**코드**: `(value + step).min(limit)`. `limit`으로 제한하는 의도는 맞지만 더하는 시점에 이미 `u8` 안에서 계산한다.
**드러나는 테스트**: 공개 테스트는 합이 255 이하라 모두 통과한다. 평가 테스트 `bump_survives_u8_overflow`의 `(250, 10, 255)`에서 `250 + 10`이 `u8` 범위를 넘어 dev 빌드의 오버플로 panic이 되어 실패한다. `bump_huge_step_with_small_limit`도 실패한다.
**왜 틀렸나**: `min(limit)`은 더하기가 끝난 뒤에 적용된다. 더하기가 panic이면 제한까지 가지 못한다.
**고치기**: 더하기를 포화 덧셈으로 바꾼다.

## 오답 2: 계수기를 일반 -로 내린다 (M2)

**코드**: `value - step`.
**드러나는 테스트**: 공개 테스트 `drop_stops_at_zero`에서 `3 - 10`이 오버플로 panic이 되어 실패한다.
**왜 틀렸나**: 요구사항 2는 0 아래로 내려가지 않고 0에서 멈추라고 한다. 일반 뺄셈은 `u8`에서 0 미만이 되면 dev 빌드에서 panic이다. release 빌드라면 255 근처로 순환하는 값이 되어 더 찾기 어려운 버그가 된다.
**고치기**: `saturating_sub`.

## 오답 3: wrapping_sub의 순서가 반대다 (M3)

**코드**: `from.wrapping_sub(to)`. 컴파일되고 panic도 없지만 거리의 방향이 거꾸로다.
**드러나는 테스트**: 공개 테스트 `distance_forward`에서 `seq_distance(10, 15)`가 5가 아니라 65531이 되어 실패한다. 평가 테스트 `distance_across_wrap`, `next_seq_is_distance_one`도 실패한다.
**왜 틀렸나**: 도착점에서 출발점을 빼야 "출발점에서 몇 칸 가면 도착점인가"가 된다. 순서를 바꾸면 도착점에서 출발점까지 거꾸로 가는 거리다.
**고치기**: `to.wrapping_sub(from)`.

## 오답 4: 상한을 한 칸 넘는 값까지 올린다 (M4)

**코드**: `value.saturating_add(step).min(limit.saturating_add(1))`. 상한을 `limit + 1`로 착각한 구현이다.
**드러나는 테스트**: 공개 테스트 `bump_stops_at_limit`에서 `bump_counter(98, 5, 100)`이 100이 아니라 101이 되어 실패한다. 평가 테스트 `bump_exact_limit_and_already_at_limit`도 실패한다.
**왜 틀렸나**: 요구사항 1의 상한은 `limit` 자체다. "상한 이하"를 "상한 미만" 계산과 섞으면 한 칸 차이가 난다.
**고치기**: `.min(limit)`.

## 오답 5: 시퀀스 번호를 일반 +로 올린다 (M5)

**코드**: `seq + 1`.
**드러나는 테스트**: 공개 테스트의 `next_seq(0)`, `next_seq(100)`은 통과한다. 평가 테스트 `next_seq_wraps_at_max`에서 `next_seq(65535)`가 오버플로 panic이 되어 실패한다.
**왜 틀렸나**: 요구사항 3은 65535 다음이 0이라고 한다. 일반 `+`는 `u16` 끝에서 dev 빌드에서 panic이고, release 빌드에서는 우연히 0이 되어 빌드 모드에 따라 동작이 달라진다.
**고치기**: `wrapping_add(1)`.

## 오답 6: 시퀀스 번호가 끝에서 멈춘다 (M6)

**코드**: `seq.saturating_add(1)`. panic은 없지만 65535에서 0으로 돌아가지 않는다.
**드러나는 테스트**: 평가 테스트 `next_seq_wraps_at_max`에서 `next_seq(65535)`가 0이 아니라 65535가 되어 실패한다. `next_seq_is_distance_one`도 실패한다.
**왜 틀렸나**: 시퀀스 번호는 순환하는 값이다. 계수기처럼 멈추게 하면 번호가 더 이상 늘지 않아 모든 새 패킷이 같은 번호를 받는다.
**고치기**: 순환이 필요한 곳에는 `wrapping_add`.
