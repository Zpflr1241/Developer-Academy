## 문제

시작 코드의 세 함수는 모두 `E0382` 계열의 오류로 컴파일되지 않는다. 그런데 세 오류의 모양은 서로 다르다.

- 튜플의 한 필드를 꺼내 간 뒤 튜플 전체를 다시 쓰려는 **부분 이동**
- `if`의 분기마다 같은 변수를 이동시킨 뒤 분기 밖에서 또 쓰려는 **조건부 이동**
- 반복문 안에서 변수를 이동시킨 뒤 같은 변수를 다시 쓰려는 **반복문 안의 이동**

컴파일러가 알려 주는 "어디서 이동했고 어디서 쓰려 했는가"를 근거로 각 함수의 소유권 흐름을 다시 설계해 오류를 없앤다. 컴파일러 도움말이 권하는 `.clone()`으로 덮는 것은 허용하지 않는다. 모든 함수는 `clone` 없이 풀린다.

## 요구사항

1. `name_length_and_record(record)`는 `(이름, 부서, 나이)` 튜플에서 이름의 **바이트 길이**(`len()`)를 구하고 `(길이, record)`를 돌려준다. 돌려주는 `record`는 입력과 필드가 모두 같다.
2. `order_by_priority(primary, fallback)`는 `primary`가 빈 문자열이 아니면 `(primary, fallback)`을, 빈 문자열이면 `(fallback, primary)`를 돌려준다. 두 값 모두 내용이 바뀌지 않는다.
3. `chunk_words(words, limit)`는 단어를 앞에서부터 이어 붙여 덩어리 목록을 만든다. 규칙은 다음과 같다.
   - 현재 덩어리가 비어 있지 않고, 다음 단어를 붙였을 때의 바이트 길이가 `limit`을 **넘으면**(`>`) 현재 덩어리를 결과에 넣고 새 덩어리를 시작한다. 합친 길이가 `limit`과 같으면 같은 덩어리에 붙인다.
   - 현재 덩어리가 비어 있으면 단어가 아무리 길어도 그대로 붙인다(`limit`보다 긴 단어는 혼자 덩어리가 된다).
   - 모든 단어를 처리한 뒤 비어 있지 않은 덩어리가 남아 있으면 그것도 결과에 넣는다. 단어가 없으면 빈 벡터를 돌려준다.
4. 세 함수 모두 `.clone()`을 사용하지 않는다(정적 검사, 0회).
5. 함수 시그니처는 바꾸지 않는다.

## 구현할 API

```rust
pub fn name_length_and_record(record: (String, String, u32)) -> (usize, (String, String, u32))
pub fn order_by_priority(primary: String, fallback: String) -> (String, String)
pub fn chunk_words(words: Vec<String>, limit: usize) -> Vec<String>
```

튜플 필드 접근(`record.0`)은 이미 배운 문법이다. 구조체는 R06에서 배우므로 이 문제는 튜플만 쓴다. 참조(`&`)는 R05에서 배우며 이 문제에 필요하지 않다. `len()`, `is_empty()` 같은 메서드 호출과 `format!`은 값을 이동하지 않는다([R04-L03](lesson:R04-L03)).

## 예시

| 호출 | 결과 |
|---|---|
| `name_length_and_record(("alice", "dev", 30))` | `(5, ("alice", "dev", 30))` |
| `order_by_priority("main", "backup")` | `("main", "backup")` |
| `order_by_priority("", "backup")` | `("backup", "")` |
| `chunk_words(["ab","cd","ef","gh","i"], 4)` | `["abcd", "efgh", "i"]` |
| `chunk_words(["ab","cd"], 4)` | `["abcd"]` |
| `chunk_words(["abcdef","x","yz"], 3)` | `["abcdef", "xyz"]` |

## 제약 조건

- Rust 1.96, 에디션 2024, 표준 라이브러리만 사용한다.
- `.clone()` 호출 0회.
- 함수의 입출력 동작(요구사항 1~3)은 오류를 고친 뒤에도 그대로여야 한다. 컴파일만 되게 하고 동작을 바꾸지 않는다.

## 채점 방식

공개 테스트는 세 함수의 대표 동작을, 평가 테스트는 한글(바이트 길이), 빈 값, 합친 길이가 `limit`과 같은 경계, `limit`보다 긴 단어, 마지막 덩어리 처리를 확인한다. 정적 검사로 `.clone()`을 막는다. 시작 코드는 컴파일되지 않으므로 컴파일 오류를 먼저 모두 없애야 한다.
