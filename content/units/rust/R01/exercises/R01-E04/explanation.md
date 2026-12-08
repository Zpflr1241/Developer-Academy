## 접근

컴파일 오류가 있으면 프로그램은 실행되지 않으므로 먼저 컴파일러의 진단을 읽는다. 이 시작 코드에서 플랫폼의 `cargo build`(rustc 1.96)가 보고하는 진단은 세 개이고, 한 번의 빌드에 모두 출력된다. 아래는 실제 출력이다.

```text
error: argument never used
  --> src/main.rs:17:35
   |
17 |     println!("합계 [{:08}]", total, qty);
   |              --------------         ^^^ argument never used
   |              |
   |              formatting specifier missing

error[E0423]: expected function, found macro `format`
  --> src/main.rs:12:19
   |
12 |     let summary = format("{} x {} = {}", price, qty, total);
   |                   ^^^^^^ not a function
   |
help: use `!` to invoke the macro
   |
12 |     let summary = format!("{} x {} = {}", price, qty, total);
   |                         +
help: consider importing this function instead
   |
 1 + use std::fmt::format;
   |

error[E0425]: cannot find value `quantity` in this scope
  --> src/main.rs:16:28
   |
16 |     println!("수량 [{:<8}]", quantity);
   |                              ^^^^^^^^ not found in this scope
```

진단은 소스 코드 순서가 아니라 컴파일러가 처리한 단계의 순서로 나온다. 서식 문자열을 검사하는 오류가 가장 먼저 나오고(매크로 확장 단계), 호출 형태와 이름을 찾지 못하는 오류가 뒤따른다(이름 해석 단계). 몇 개가 한꺼번에 나오는지는 컴파일러 구현에 달려 있으므로 고친 뒤에는 반드시 다시 빌드해 남은 진단이 없는지 확인한다.

## 모범 답안 해설

| 진단 | 위치 | 원인 | 수정 |
|---|---|---|---|
| `argument never used` | 17번째 줄, 합계 출력 | 자리 표시자 `{:08}`은 하나인데 인자는 `total`, `qty` 두 개다. `--------------` 밑줄은 자리 표시자가 모자란 서식 문자열을, `^^^`는 쓰이지 않은 인자를 가리킨다 | 요구사항의 3줄은 합계 하나만 출력하므로 남는 인자 `qty`를 지운다. 자리 표시자를 하나 더 넣으면 컴파일은 되지만 출력이 명세와 달라진다 |
| `error[E0423]: expected function, found macro `format`` | 12번째 줄, 4줄째 문자열 만들기 | `format!`의 느낌표를 빠뜨려 일반 함수 호출처럼 썼다 | 첫 번째 help대로 `format!`으로 고친다. 두 번째 help(`use std::fmt::format;` 추가)는 같은 이름의 다른 함수를 가져오라는 제안이라 의도와 다르다. 적용하면 다른 컴파일 오류가 이어진다 |
| `error[E0425]: cannot find value `quantity` in this scope` | 16번째 줄, 수량 출력 | 이 범위에 `quantity`라는 이름이 없다. 이름이 선언된 것과 너무 달라 help 제안도 나오지 않는다 | 위에서 선언한 변수를 직접 찾는다. 수량은 `let qty`로 선언되어 있으므로 `qty`로 고친다 |

낯선 오류 코드는 `rustc --explain E0423`처럼 입력하면 원인과 예제를 볼 수 있다. 코드가 없는 `argument never used`는 진단의 밑줄 그림과 요약만으로 판단한다. 세 곳을 고치면 컴파일이 되고, 서식 지정자(`{:>8}` 오른쪽 정렬, `{:<8}` 왼쪽 정렬, `{:08}` 0 채움)는 이미 올바르게 적혀 있어 출력이 요구사항과 일치한다. 그래도 예시 입력으로 실행해 대괄호 안의 공백과 0을 눈으로 비교한다. 컴파일러는 출력이 명세와 같은지 알지 못한다.

## 복잡도와 대안

입력 크기와 무관한 상수 시간 프로그램이다. `summary`를 따로 만들지 않고 마지막 줄을 `println!("{} x {} = {}", price, qty, total);`로 바로 출력해도 같은 결과다. 서식 문자열에 변수 이름을 직접 넣는 방식(`{price:>8}`, `{total:08}`)을 쓰면 인자 개수가 어긋날 위험이 줄어든다.

## 배운 점

- 진단의 첫 줄은 무엇이 문제인지, `-->`는 어디인지, `help`는 어떻게 고칠지를 알려 준다.
- help가 둘 이상이거나 아예 없을 수 있다. 제안은 의도(문제 명세)와 맞는지 확인한 뒤 적용한다.
- 서식 인자 개수 오류는 자리 표시자와 인자 중 어느 쪽을 고칠지 컴파일러가 정해 주지 않는다. 기대 출력이 정한다.
- 한 번의 빌드가 여러 오류를 함께 보고할 수 있다. 하나씩 고치고 다시 빌드한다.
