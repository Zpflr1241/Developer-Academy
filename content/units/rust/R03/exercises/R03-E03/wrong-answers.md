## 오답 1: 시작값 자신을 건너뛴다 (M1)
**코드**: `let mut n = start + 1;`로 시작한다. 반복 구조는 맞다.
**드러나는 테스트**: `first_multiple_ending_start_itself_matches`. `first_multiple_ending(63, 7, 3)`이 63이어야 하는데 133이 나온다. 공개 테스트의 시작값 10, 50은 조건을 만족하지 않아 통과한다.
**왜 틀렸나**: 요구사항 1번은 `start` 이상, 즉 시작값을 포함한다.
**고치기**: `n`을 `start`로 시작하고 검사한 뒤에 1을 더한다.

## 오답 2: 두 번째로 찾은 수를 돌려준다 (M2)
**코드**: 조건을 처음 만족했을 때 멈추지 않고 두 번째 만족에서 `break`한다. 증가 위치나 카운터를 잘못 두면 생긴다.
**드러나는 테스트**: `first_multiple_ending_finds_first_match`(10, 7, 3에서 63이 아니라 133), 그리고 평가 테스트 `first_multiple_ending_start_itself_matches`, `first_multiple_ending_start_just_after_match`, `first_multiple_ending_distant_and_large_start`.
**왜 틀렸나**: "가장 작은 수"는 첫 번째로 조건을 만족하는 수다.
**고치기**: 조건이 처음 참이 되는 순간 `break n;`한다.

## 오답 3: 열 우선 순서로 훑는다 (M3)
**코드**: 바깥 반복이 `col`, 안쪽 반복이 `row`다. 일치하는 칸이 하나뿐인 입력에서는 맞는다.
**드러나는 테스트**: `find_first_over_uses_row_major_order`. 격자의 (0, 3)과 (1, 0)이 모두 조건을 만족할 때 기대는 (0, 3)인데 열 우선은 (1, 0)을 돌려준다. `find_first_over_stops_at_first_match_across_rows`에서도 열 0의 (2, 0)을 먼저 만나 (0, 2) 대신 (2, 0)이 나온다.
**왜 틀렸나**: 요구사항 3번은 행 우선 순서를 정한다.
**고치기**: 행을 바깥, 열을 안쪽 반복으로 쓴다.

## 오답 4: 안쪽 반복만 빠져나온다 (M4)
**코드**: 레이블 없이 `break;`를 쓰고 `found`에 좌표를 계속 덮어쓴다. 안쪽 `break`는 현재 행의 첫 일치에서 멈추지만 바깥 반복은 다음 행으로 넘어간다.
**드러나는 테스트**: `find_first_over_stops_at_first_match_across_rows`(기대 (0, 2)인데 마지막으로 일치한 행의 첫 칸 (3, 3)), `find_first_over_uses_row_major_order`, `find_first_over_negative_limit`. 일치하는 행이 하나뿐인 입력에서는 드러나지 않는다. 이 풀이는 레이블 `break`를 요구하는 정적 검사에서도 걸린다.
**왜 틀렸나**: `break`는 가장 안쪽 반복만 끝낸다. "처음"을 찾았으면 모든 반복을 끝내야 한다.
**고치기**: 바깥 반복에 레이블을 붙이고 `break '레이블;`을 쓴다.

## 오답 5: 마지막 열을 검사하지 않는다 (M5)
**코드**: 안쪽 반복을 `0..3`으로 써서 열 3을 건너뛴다. 범위 `a..b`가 b를 포함하지 않는다는 점을 놓친 off-by-one이다.
**드러나는 테스트**: `find_first_over_only_in_last_column`(결과가 (2, 3)이어야 하는데 (4, 4)), `find_first_over_first_and_last_cells`, `find_first_over_uses_row_major_order`(열 3의 (0, 3)을 건너뛰어 (1, 0)).
**왜 틀렸나**: 열 인덱스는 0부터 3까지 네 칸이다. `0..4`가 0, 1, 2, 3을 모두 낸다.
**고치기**: 열 범위를 `0..4`로 쓴다.

## 오답 6: limit 이상을 찾는다 (M6)
**코드**: 조건을 `grid[row][col] >= limit`으로 쓴다.
**드러나는 테스트**: `find_first_over_equal_value_is_not_over`(limit과 같은 3이 첫 칸 (0, 0)에서 일치해 (1, 2) 대신 (0, 0)), `find_first_over_negative_limit`, 그리고 공개 테스트 `find_first_over_without_match_returns_grid_size`(모두 0이고 limit이 0일 때), `find_first_over_first_and_last_cells`(마지막 칸만 1인 격자에서 limit 0과 같은 첫 칸 (0, 0)을 고른다).
**왜 틀렸나**: 요구사항 3번은 "보다 큰" 값만 조건을 만족한다고 정했다.
**고치기**: 비교를 `>`로 쓴다.
