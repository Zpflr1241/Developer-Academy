## M1: 분기 조건을 fallback으로 잡는다

어떤 코드인가: `if fallback.is_empty() { (fallback, primary) } else { (primary, fallback) }`처럼 단일 `if` 구조는 맞게 만들었지만 검사 대상을 잘못 골랐다. 컴파일은 된다.

어떤 테스트에서 드러나는가: `swaps_when_primary_empty`(primary만 비어 있음)와 `empty_fallback_keeps_order`(fallback만 비어 있음)에서 실패한다. 두 값이 모두 비어 있지 않거나 모두 비어 있으면 두 조건의 결과가 같으므로 `does_not_swap_two_non_empty_values`, `both_empty_gives_two_empty_strings`는 통과한다. 한쪽만 비어 있는 입력이 있어야 드러나는 결함이다.

왜 틀렸는가: 요구사항 2는 `primary`가 비어 있는지로 판단한다. 오류를 없애려고 코드를 다시 쓰다 조건을 잘못 옮겼다.

어떻게 고치는가: 조건을 `primary.is_empty()`로 한다.

## M2: 마지막 덩어리를 결과에 넣지 않는다

어떤 코드인가: 반복이 끝난 뒤 `if !current.is_empty() { chunks.push(current); }`를 지운다. 마지막에 `current`를 사용하지 않아 컴파일 오류 하나를 줄이는 지름길처럼 보일 수 있다.

어떤 테스트에서 드러나는가: `chunks_words_up_to_limit`에서 마지막 `"i"`가 사라지고, `single_word_gives_single_chunk`는 빈 벡터를 돌려준다.

왜 틀렸는가: 요구사항 3은 남은 마지막 덩어리도 결과에 넣으라고 한다. 오류를 피하려고 필요한 동작을 삭제하면 안 된다.

어떻게 고치는가: 반복 뒤의 `push`를 유지한다. 반복 안의 이동 문제는 재대입으로 풀린다.

## M3: 합친 길이가 limit과 같을 때도 덩어리를 나눈다

어떤 코드인가: 비교를 `current.len() + word.len() >= limit`로 쓴다.

어떤 테스트에서 드러나는가: `exact_fit_stays_in_same_chunk`에서 `["ab", "cd"]`와 `limit = 4`의 결과가 `["ab", "cd"]`가 되어 기대값 `["abcd"]`와 다르다.

왜 틀렸는가: 요구사항 3은 길이가 `limit`을 **넘을 때만**(`>`) 나눈다고 정한다. 같으면 같은 덩어리에 들어간다.

어떻게 고치는가: 엄격한 `>`로 비교한다.

## M4: 이름의 길이를 문자 수로 센다

어떤 코드인가: `record.0.chars().count()`로 길이를 구한다. 부분 이동 문제는 해결했지만 길이의 의미가 바뀌었다.

어떤 테스트에서 드러나는가: `name_length_counts_bytes`에서 `"홍길동"`의 길이가 3으로 나와 기대값 9와 다르다. 영어 이름만 쓰는 공개 테스트는 통과하므로 평가 테스트에서 드러난다.

왜 틀렸는가: 요구사항 1은 바이트 길이(`len()`)를 요구한다.

어떻게 고치는가: `record.0.len()`을 쓴다.
