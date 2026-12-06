## 문제
`src/lib.rs`에는 네 개의 공개 함수가 있고 지금은 컴파일되지 않는다. 컴파일러는 이미 이동(move)된 값을 다시 사용했다는 오류(E0382)를 보고한다. 컴파일러 메시지를 읽고 원인을 찾아, 각 함수가 아래 요구사항대로 동작하도록 코드를 고친다. 오류가 나는 곳마다 원인이 조금씩 다르므로 같은 처방을 반복해서 쓰지 말고 원인에 맞는 해결 방법을 고른다.

컴파일러 메시지를 읽는 순서는 다음과 같다.
1. `error[E0382]` 줄에서 어떤 변수가 문제인지 확인한다.
2. `move occurs because ... does not implement the Copy trait`와 `value moved here` 표시에서 값이 이동한 지점을 찾는다.
3. `value borrowed here after move` 또는 `value used here after move` 표시에서 이동 후 사용한 지점을 찾는다.
4. 컴파일러의 `help` 제안은 참고만 한다. 제안대로 하면 요구사항이나 복제 제한을 어길 수 있다.

## 요구사항
1. `name_report(name)`은 `"<name>: <name의 바이트 길이>"` 문자열을 반환한다. 예: `"rust"`는 `"rust: 4"`. 길이는 `len()`, 즉 바이트 수이므로 `"한글"`은 `"한글: 6"`이다. 빈 문자열은 `": 0"`이다.
2. `describe(word)`는 `"<word>: 모음 <개수>개"`를 반환한다. 모음은 **소문자** `a`, `e`, `i`, `o`, `u`만 센다. 대문자 모음, `y` 같은 다른 영문자, 한글은 세지 않는다. 예: `"banana"`는 `"banana: 모음 3개"`, `"Apple"`은 `"Apple: 모음 1개"`.
3. `summarize(v)`는 `(내림차순으로 정렬한 벡터, 정렬 전 원소 개수)`를 반환한다. 중복 값은 모두 유지하고 음수와 0도 정렬에 포함한다. 빈 벡터는 `(빈 벡터, 0)`이다.
4. `make_backup(s)`는 `(원본, 백업)`을 반환한다. 둘은 내용이 같고 서로 독립된 `String`이어서 한쪽을 수정해도 다른 쪽은 변하지 않는다.
5. 컴파일에 성공해야 하며 위 동작을 모두 지켜야 한다.
6. 파일 전체에서 `.clone()` 호출은 **1회 이하**여야 하고, 사본은 `.clone()`으로만 만든다. `.clone()` 대신 다른 방법으로 같은 내용의 사본을 만드는 것(`.to_owned()`, `.to_string()`, `.to_vec()`, `.as_str()`을 거친 `String::from`, `.repeat(1)`, 값 하나를 그대로 옮겨 적는 `format!("{}", x)` 등)도 금지한다. 복제가 정말 필요한 곳이 어디인지, 값을 쓰는 순서나 함수 설계를 바꾸면 되는 곳이 어디인지 구분한다.

## 구현할 API
`src/lib.rs`의 공개 함수 시그니처는 바꾸지 않는다. 비공개 도우미 함수(`count_vowels`, `sort_desc`)의 시그니처와 본문은 필요하면 바꿔도 된다.

```rust
pub fn name_report(name: String) -> String
pub fn describe(word: String) -> String
pub fn summarize(v: Vec<i32>) -> (Vec<i32>, usize)
pub fn make_backup(s: String) -> (String, String)
```

## 예시
| 호출 | 결과 |
|---|---|
| `name_report(String::from("rust"))` | `"rust: 4"` |
| `describe(String::from("banana"))` | `"banana: 모음 3개"` |
| `summarize(vec![3, 1, 2])` | `(vec![3, 2, 1], 3)` |
| `make_backup(String::from("data"))` | `("data", "data")` |

## 제약 조건
- 에디션 2024, 표준 라이브러리만 사용한다.
- 공개 함수 시그니처에 참조 타입(`&`)을 도입하지 않는다. 참조는 R05에서 배운다.
- `.clone()`은 파일 전체에서 1회 이하다. `.to_owned()`, `.to_string()`, `.to_vec()`, `.as_str()`, `.as_slice()`, `.repeat()`와 `format!("{}", x)`처럼 값 하나만 그대로 옮겨 적는 `format!`은 사용하지 않는다. `format!("{}: {}", a, b)`처럼 여러 값을 엮어 새 문자열을 만드는 것은 허용한다.
- `src/lib.rs`에 `#[cfg(test)]` 테스트를 넣지 않는다.

## 채점 방식
공개 테스트는 네 함수의 대표 동작을 확인한다. 평가 테스트는 빈 입력, 한글 바이트 길이, 대문자 모음과 `y`처럼 모음이 아닌 글자, 중복과 음수가 있는 정렬, 백업이 원본과 독립적인지를 확인한다. 정적 검사는 `.clone()` 횟수와 다른 방법으로 사본을 만드는 우회를 확인한다. 하나라도 어기면 통과하지 못한다.
