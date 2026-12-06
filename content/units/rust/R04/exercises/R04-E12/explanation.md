## 접근

시작 코드의 clone은 모두 "컴파일러가 이동되었다고 화를 낼까 봐" 넣은 방어적 복제다. 각 clone이 정말 필요한지 판단하는 기준은 하나다. **복제한 뒤에 원본을 다시 쓰는가?** 쓰지 않으면 복제 대신 소유권을 넘기면 된다. 이 코드에서 필요한 복제는 하나도 없다.

| 위치 | 시작 코드 | 불필요한 이유 |
|---|---|---|
| `split_errors` | `for line in lines.clone()` | `lines`는 이후 쓰이지 않는다. 그대로 소비한다 |
| `split_errors` | `errors.push(line.clone())`, `others.push(line.clone())` | `line`은 반복마다 이미 소유한 값이고 한 번만 `push`된다 |
| `add_prefix` | `prefix.clone()`, `line.clone()` | `format!`은 인자를 읽기만 한다 |
| `merge_sections` | `first.clone()` | `first`는 이후 쓰이지 않는다. 소유권을 그대로 가져온다 |
| `build_report` | `lines.clone()` | `lines`는 `split_errors`에 넘긴 뒤 쓰이지 않는다 |
| `build_report` | `errors.clone()` | 개수를 소비 전에 구하면 복제가 필요 없다 |

## 모범 답안 해설

대부분은 단순 삭제다. 그러나 `.clone()` 글자만 기계적으로 지우면 두 곳에서 E0382가 난다. `add_prefix`의 `let p = prefix;`는 반복마다 `prefix`를 `p`로 이동하므로 두 번째 반복에서 "이전 반복에서 이동됨" 오류가 나고, `build_report`는 `errors`를 넘긴 뒤 `errors.len()`을 부른다. 두 곳 모두 소유권 흐름을 다시 봐야 풀린다. `build_report`의 마지막 clone이 이 문제의 핵심이다. 시작 코드는 `merge_sections(errors.clone(), others)` 뒤에 `errors.len()`을 호출하려고 `errors`를 복제해 넘겼다. 원본을 되살려 두려는 선택이다. 그러나 필요한 것은 `errors`의 길이뿐이고 길이는 `usize`(Copy)다. 소비하기 전에 `let error_count = errors.len();`로 구해 두면 `errors`를 그대로 넘겨도 된다. 즉 clone은 소비 순서를 잘못 잡은 증상이었다.

`add_prefix`에서 `format!("{}{}", prefix, line)`은 `prefix`와 `line`을 읽기만 하고 새 문자열을 만든다. 따라서 `prefix`를 반복마다 복제하거나 `p` 같은 변수로 옮길 필요 없이 `format!`에 바로 넘기면 된다. 새 문자열이 만들어지는 곳은 여기뿐이다.

`split_errors`와 `merge_sections`는 입력 문자열을 한 번도 새로 만들지 않는다. 결과의 `String`은 입력의 그 `String`이다. 평가 테스트가 힙 버퍼 주소로 이를 확인하므로 `push_str`로 새로 베끼는 우회는 통과하지 못한다.

## 복잡도와 대안

시작 코드는 줄 수 $n$에 대해 $O(n)$이지만 오류 분류와 병합에서 모든 줄을 여러 번 복제해 힙 할당이 여러 배로 늘어난다. 리팩터링 후에는 `add_prefix`의 새 문자열 $n$개만 할당한다. 참조(R05)를 배우면 `build_report`가 입력을 빌려 읽는 설계도 가능하지만 이 문제의 시그니처는 소유권을 넘기는 형태로 고정되어 있다. clone이 정말 필요한 경우는 "같은 값이 두 곳에서 독립적으로 살아남아야 할 때"다. 이 코드에는 그런 곳이 없다.

## 배운 점

- clone은 값을 이동시킨 뒤 다시 쓰려는 설계의 증상일 수 있다. 소비하기 전에 필요한 값을 계산하는 것만으로 사라진다.
- 이미 소유한 값(`for` 안의 `line`, 함수 인자)을 다시 복제하는 것은 거의 항상 불필요하다.
- `format!` 같은 매크로는 인자를 읽기만 한다. "읽기"와 "소비"를 구분한다.
- 리팩터링은 동작을 바꾸지 않아야 한다. 단순화 중에 순서나 분류 기준을 바꾸는 실수가 흔하다.
