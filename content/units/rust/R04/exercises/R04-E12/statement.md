## 문제

아래 로그 처리 코드는 내용(줄의 순서, 분류, 개수)이 올바른 결과를 내지만 곳곳에 `.clone()`이 들어 있다. 작성자가 "값이 이미 이동되었다"는 컴파일러 오류를 피하려고 clone을 덧붙인 흔적이다. 이 clone들은 불필요한 힙 할당과 복사를 만든다. 소유권이 어디서 어디로 흐르는지 분석해 **동작을 바꾸지 않고** clone을 모두 없애도록 코드를 재구성한다. 함수 시그니처는 그대로 두고 내부 구조는 자유롭게 바꿔도 된다.

## 요구사항

1. `split_errors(lines)`는 줄이 `"ERROR"`로 **시작하면** 앞 벡터에, 그렇지 않으면 뒤 벡터에 담아 `(오류 줄들, 나머지 줄들)`을 돌려준다. 각 벡터 안의 순서는 입력 순서와 같다. 빈 줄은 나머지 줄에 속한다.
2. `add_prefix(lines, prefix)`는 모든 줄 앞에 `prefix`를 붙인 새 벡터를 돌려준다. 줄의 순서와 개수는 같고, `prefix`가 빈 문자열이면 줄 내용이 같다.
3. `merge_sections(first, second)`는 `first`의 줄 뒤에 `second`의 줄을 이어 붙인 벡터를 돌려준다.
4. `build_report(lines, prefix)`는 `lines`를 `split_errors`로 나누고, 오류 줄을 먼저 나머지 줄을 나중에 `merge_sections`로 합친 뒤 `add_prefix`를 적용한 벡터와 **오류 줄의 개수**를 `(보고서, 오류 줄 개수)`로 돌려준다.
5. `split_errors`와 `merge_sections`는 새 문자열을 만들지 않고 입력의 `String`을 그대로 옮긴다. 평가 테스트가 결과 문자열이 입력과 같은 힙 버퍼를 쓰는지 확인한다([R04-L03](lesson:R04-L03) 예제처럼 `as_ptr()`로 얻은 힙 버퍼 시작 주소를 호출 전후에 비교한다. 이동은 주소를 바꾸지 않고, 복제는 새 버퍼를 만들어 주소가 달라진다).
6. 제출 코드에 `.clone()`이 하나도 없어야 한다(0회, 정적 검사).
7. 복제를 다른 호출로 우회하지 않는다. `.cloned()`, `.to_owned()`, `.to_vec()`, `.to_string()`, `String::from(... .as_str())`는 정적 검사로 금지된다.
8. 함수 시그니처는 바꾸지 않는다. `mut` 키워드를 매개변수 앞에 붙이는 것은 시그니처 변경으로 보지 않는다.

## 구현할 API

```rust
pub fn split_errors(lines: Vec<String>) -> (Vec<String>, Vec<String>)
pub fn add_prefix(lines: Vec<String>, prefix: String) -> Vec<String>
pub fn merge_sections(first: Vec<String>, second: Vec<String>) -> Vec<String>
pub fn build_report(lines: Vec<String>, prefix: String) -> (Vec<String>, usize)
```

시작 코드가 이미 이 시그니처로 올바르게 동작한다. `format!`은 인자를 이동하지 않고 읽기만 한다. 참조(`&`)는 R05에서 배우며 이 문제에 필요하지 않다.

## 예시

| 호출 | 결과 |
|---|---|
| `split_errors(["INFO a", "ERROR b", "WARN c"])` | `(["ERROR b"], ["INFO a", "WARN c"])` |
| `split_errors(["INFO no ERROR"])` | `([], ["INFO no ERROR"])` |
| `add_prefix(["a", "b"], "> ")` | `["> a", "> b"]` |
| `merge_sections(["1", "2"], ["3"])` | `["1", "2", "3"]` |
| `build_report(["INFO a", "ERROR b", "WARN c"], "# ")` | `(["# ERROR b", "# INFO a", "# WARN c"], 1)` |

## 제약 조건

- Rust 1.96, 에디션 2024, 표준 라이브러리만 사용한다.
- `.clone()` 0회. 동작과 시그니처는 그대로 유지한다.
- 시작 코드는 공개 테스트와 내용을 비교하는 평가 테스트는 통과하지만, 정적 검사(clone 0회)와 복제 여부를 확인하는 평가 테스트(요구사항 5)에서 실패한다. 리팩터링 후에는 정적 검사와 테스트를 모두 통과해야 한다.

## 채점 방식

공개·평가 테스트가 동작 보존을 확인한다. 평가 테스트에는 분류 기준의 경계(맨 앞의 `ERROR`만 오류), 빈 입력, 순서 유지, `split_errors`와 `merge_sections`가 문자열을 복제하지 않는지 확인하는 테스트가 있다. 정적 검사가 `.clone()`과 복제 우회 호출을 막는다. 제출 후 체크리스트(rubric)로 스스로 점검한다.
