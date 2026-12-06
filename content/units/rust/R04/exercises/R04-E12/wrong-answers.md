## M1: 병합 순서가 바뀐다

어떤 코드인가: `merge_sections`를 `let mut merged = second;`로 시작해 `first`의 줄을 뒤에 붙인다. clone을 없애는 과정에서 "먼저 받은 쪽"을 바꿔 소유권 이동은 깔끔해졌지만 순서가 뒤집혔다.

어떤 테스트에서 드러나는가: `merges_first_then_second`, `builds_report_with_errors_first`. 보고서에서 오류 줄이 맨 앞에 오지 않는다.

왜 틀렸는가: 요구사항 3, 4는 `first`의 줄이 앞에 오라고 한다. 리팩터링은 소유권 흐름만 바꿔야 하고 결과 순서를 바꾸면 안 된다.

어떻게 고치는가: `let mut merged = first;`로 `first`를 시작점으로 삼고 `second`를 뒤에 붙인다.

## M2: 오류 줄 개수를 잘못된 벡터에서 구한다

어떤 코드인가: `build_report`가 `let error_count = others.len();`로 나머지 줄의 개수를 돌려준다. 호출 순서를 옮기다 변수를 헷갈린 경우다.

어떤 테스트에서 드러나는가: `builds_report_with_errors_first`(오류 1개, 나머지 2개)에서 2가 나와 실패한다. 오류와 나머지의 수가 우연히 같으면 놓칠 수 있다.

왜 틀렸는가: 요구사항 4는 오류 줄의 개수를 돌려주라고 한다.

어떻게 고치는가: `split_errors`의 첫 번째 결과인 `errors`의 길이를 `merge_sections`에 넘기기 전에 구한다.

## M3: 새 문자열을 만들어 베낀다

어떤 코드인가: `split_errors`에서 `let mut copy = String::new(); copy.push_str(line.as_str());`로 복사본을 만들어 `push`한다. `.clone()`과 금지된 우회 호출을 쓰지 않아 정적 검사는 통과한다.

어떤 테스트에서 드러나는가: `split_moves_buffers_without_copying`. 결과 문자열이 입력과 다른 힙 버퍼를 쓰므로 실패한다.

왜 틀렸는가: 요구사항 5는 입력 `String`을 그대로 옮기라고 한다. 호출 이름을 바꿔도 같은 내용을 새 힙에 할당하면 복제다.

어떻게 고치는가: 꺼낸 `line`을 그대로 `push`한다.

## M4: ERROR가 어디에 있어도 오류 줄로 본다

어떤 코드인가: `line.contains("ERROR")`로 분류한다. 복잡한 분기를 단순화하다 조건이 바뀌었다.

어떤 테스트에서 드러나는가: `only_leading_error_counts`. `"INFO no ERROR here"`가 오류 줄로 분류된다.

왜 틀렸는가: 요구사항 1은 줄이 `"ERROR"`로 **시작하는** 경우만 오류 줄이라고 한다.

어떻게 고치는가: `starts_with("ERROR")`를 유지한다.
