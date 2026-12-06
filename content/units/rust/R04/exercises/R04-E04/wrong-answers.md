## M1: 대문자 모음까지 센다
**코드**: 도우미 `count_vowels`의 `match`에 `'A' | 'E' | 'I' | 'O' | 'U'`를 추가한다.
**드러나는 테스트**: `describe_ignores_uppercase_vowels`. `"Apple"`은 모음 1개가 기대되지만 2개가 나온다.
**왜 틀렸나**: 요구사항 2번은 소문자 모음만 세도록 정했다.
**고치기**: 소문자 `a`, `e`, `i`, `o`, `u`만 매칭한다.

## M2: 오름차순으로 반환한다
**코드**: `sort_desc`에서 `v.reverse()`를 빼 오름차순이 된다.
**드러나는 테스트**: `summarize_sorts_descending_and_counts`, `summarize_keeps_duplicates_and_negatives`. `[3, 1, 2]`는 `[3, 2, 1]`이 기대되지만 `[1, 2, 3]`이 나온다.
**왜 틀렸나**: 요구사항 3번은 내림차순을 요구한다. 컴파일 오류만 고치고 동작 확인을 건너뛰면 생기는 실수다.
**고치기**: 정렬 뒤 `reverse()`를 한다.

## M3: 백업을 빈 문자열로 만든다
**코드**: `(s, String::new())`.
**드러나는 테스트**: `make_backup_returns_same_content_twice`, `make_backup_values_are_independent`. 백업이 `"data"`가 아니라 빈 문자열이다.
**왜 틀렸나**: 컴파일 오류는 사라지지만 원본과 같은 내용의 백업이라는 요구사항 4번을 어긴다. 오류를 없애는 것이 목표가 아니라 올바른 동작이 목표다.
**고치기**: `(s.clone(), s)`로 같은 내용의 독립된 값을 만든다.

## M4: 바이트 수 대신 글자 수를 센다
**코드**: `name.chars().count()`.
**드러나는 테스트**: `name_report_counts_bytes_for_hangul`. `"한글"`은 `"한글: 6"`이 기대되지만 `"한글: 2"`가 나온다.
**왜 틀렸나**: 요구사항 1번은 `len()`, 즉 바이트 수를 요구한다.
**고치기**: `name.len()`을 쓴다.

## 정적 검사에 걸리는 풀이
모든 이동 오류를 `.clone()`으로 덮으면 컴파일은 되어도 `clone-budget` 검사에서 탈락한다. `.clone()` 대신 `to_owned()`, `to_string()`, `to_vec()`, `String::from(s.as_str())`로 사본을 만들면 `no-copy-workaround`, `let owner = format!("{}", name);`처럼 값 하나를 그대로 옮겨 적으면 `no-format-copy` 검사에서 탈락한다. 이름만 다를 뿐 모두 힙 데이터를 복사하는 복제이기 때문이다. 복제는 `make_backup`에서 `.clone()` 한 번으로만 쓴다.
