---
id: J03-L01
unit: J03
title: 조건문과 switch 식
order: 1
summary: if-else 사슬에서 조건이 위에서 아래로 평가되는 방식과 조건의 상호 배타성, 중첩 조건의 평탄화, 전통적 switch의 fall-through 결함, Java 17의 화살표 switch 식과 yield, 완전성 검사, 문자열 switch의 동작과 case 레이블의 조건을 설명한다.
objectives:
  - if-else 사슬에서 조건의 평가 순서와 경계값이 속하는 분기를 근거로 실행 결과를 예측하고 조건을 올바른 순서로 배열한다
  - 중첩된 조건문을 조건의 결합과 else-if 재배열로 평탄화하되 모든 입력에 대한 결과가 보존되는지 확인한다
  - 중괄호 없는 if와 댕글링 else가 만드는 결함을 찾아 수정한다
  - 전통적 switch의 fall-through와 화살표 switch의 차이를 설명하고 break 누락 결함을 찾는다
  - switch 식의 값, yield, 완전성 검사 규칙을 적용해 컴파일 오류를 예측하고 수정한다
  - 분기에서 지역 변수가 명확하게 할당되는 조건을 설명하고 컴파일 오류를 수정한다
prerequisites: [J02-L04]
estimated_minutes: 55
related_exercises: [J03-E02, J03-E06]
examples: [J03-L01-X01, J03-L01-X02, J03-L01-X03, J03-L01-X04, J03-L01-X05, J03-L01-X06, J03-L01-X07]
references:
  - {title: "The Java Language Specification, Java SE 17, 14.9 The if Statement", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-14.html#jls-14.9"}
  - {title: "The Java Language Specification, Java SE 17, 14.11 The switch Statement", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-14.html#jls-14.11"}
  - {title: "The Java Language Specification, Java SE 17, 15.28 switch Expressions", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.28"}
  - {title: "The Java Language Specification, Java SE 17, Chapter 16. Definite Assignment", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-16.html"}
  - {title: "JEP 361: Switch Expressions", url: "https://openjdk.org/jeps/361"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- if-else 사슬에서 조건이 위에서 아래로 한 번에 하나씩 평가된다는 점을 이용해, 조건의 순서와 경계값(`>`와 `>=`)이 결과를 어떻게 바꾸는지 예측한다.
- 깊게 중첩된 조건문을 조건의 결합(`&&`, `||`)과 else-if 재배열로 평탄화하고, 평탄화 전후의 결과가 같은지 확인한다.
- 중괄호 없는 `if`와 댕글링 else가 의도와 다르게 동작하는 이유를 설명한다.
- 전통적인 `switch` 문의 fall-through가 왜 결함의 원인이 되는지 설명하고, 화살표 `switch`로 바꿔 쓴다.
- `switch` 식이 값을 내는 방식, `yield`, 완전성 검사를 적용해 컴파일 오류를 예측하고 고친다.
- 한쪽 분기에서만 대입한 지역 변수가 왜 읽히지 않는지 명확한 할당 규칙으로 설명한다.

## 선수 지식

- [연산자와 평가 순서](lesson:J02-L04): 비교 연산자, 논리 연산자 `&&`·`||`·`!`, 단락 평가. 이 강의의 조건식은 모두 이 연산자로 만든다.
- [변수 선언과 초기화 규칙](lesson:J02-L02): 지역 변수는 읽기 전에 반드시 값이 대입되어야 하며, 분기에 걸친 경우의 규칙은 이 강의로 미루어 두었다. 아래 "분기와 명확한 할당"에서 다룬다.
- [기본형과 메모리 표현](lesson:J02-L01), [형변환과 오버플로](lesson:J02-L03): `int`·`char`·`long`의 구분. `switch`가 받는 타입을 따질 때 필요하다.
- J01에서 다룬 `Scanner`의 `nextInt()`, `next()`. 예제가 표준 입력으로 값을 받는다.
- 이 강의의 모든 코드는 `main` 안에 쓴다. 메서드를 정의하는 방법은 J05 단원에서 다루므로 여기서는 새 메서드를 만들지 않는다. 조기 `return`을 설명하는 부분만 메서드가 필요한데, 그 부분은 짧은 설명용 조각으로만 보이고 J05에서 다시 다룬다.
- 문자열 비교용 `equals` 같은 `String` 메서드는 J04에서 다룬다. 이 강의에서 문자열은 리터럴과 `Scanner.next()`로 읽은 값을 `switch`의 대상으로 쓰는 데에만 나온다.

## 개념과 배경

### 조건문이 하는 일

프로그램은 기본적으로 위에서 아래로 한 문장씩 실행된다. 조건문은 이 흐름을 갈라, 어떤 조건이 참일 때만 어떤 문장을 실행하게 한다. Java에는 두 가지 갈래 도구가 있다.

- **`if`/`else`**: 임의의 `boolean` 식을 조건으로 쓴다. 범위 검사(`score >= 90`), 복합 조건(`age >= 7 && coupon == 1`)처럼 표현력이 가장 넓다.
- **`switch`**: 하나의 값(선택자)을 여러 상수와 비교해 갈래를 고른다. "값이 1이면, 2이면, 3이면"처럼 같은 값 하나의 경우를 나열할 때 의도가 잘 드러난다.

둘은 서로를 대체할 수 있는 경우가 많지만 전달하는 의미가 다르다. 범위나 복합 조건은 `switch`로 쓸 수 없고, 상수 열 가지를 나열하는 경우는 `if` 열 개보다 `switch`가 읽기 쉽다.

### 조건의 상호 배타성

분기 코드의 정확성은 "어떤 입력이 정확히 하나의 분기로 가는가"에 달려 있다. 모든 입력이 어느 분기에도 가지 않거나(누락), 둘 이상의 분기에 해당하는(중복) 설계는 결함이다. 두 도구는 이 문제를 다르게 처리한다.

- 서로 독립인 `if` 여러 개는 각자 검사된다. 조건이 겹치면 여러 블록이 실행된다.
- `if`-`else if`-`else` 사슬은 앞 조건이 거짓일 때만 다음 조건을 검사한다. 어떤 입력이든 최대 하나의 분기만 실행된다. 대신 뒤쪽 조건은 "앞 조건이 모두 거짓"이라는 사실을 암묵적으로 가정한다.

이 암묵적 가정 때문에 사슬에서는 조건의 순서가 곧 의미이다. 범위를 나눌 때는 좁은 범위(높은 기준)를 먼저 쓰고 넓은 범위를 뒤에 둔다.

### 존재 이유: switch 식이 생긴 배경

전통적인 `switch` 문은 C 언어의 문법을 이어받아, 일치하는 `case`로 점프한 뒤 `break`를 만나기 전까지 아래로 계속 실행한다. 이 설계는 몇 가지 상황에서 편리하지만 `break`를 빼먹는 실수가 흔한 결함이 되었다. 또한 `switch`가 값을 직접 만들지 못해, 결과를 변수에 담으려면 모든 `case`에서 대입을 반복해야 했다. Java 14에서 표준이 된 화살표 `switch`와 `switch` 식(JEP 361)은 이 두 문제를 해결한다. 화살표 형태는 fall-through가 없고, `switch` 식은 값을 만들며 모든 경우를 다루었는지 컴파일러가 검사한다. 이 교재는 Java 17을 기준으로 하며, 패턴 매칭 `switch`는 Java 17에서 미리보기 기능이므로 다루지 않는다.

## 문법과 사용법

### if-else 사슬

```java
if (조건1) {
    // 조건1이 참일 때
} else if (조건2) {
    // 조건1이 거짓이고 조건2가 참일 때
} else {
    // 위 조건이 모두 거짓일 때
}
```

`else if`는 새로운 키워드가 아니라 `else` 뒤에 `if` 문이 하나 오는 구조이다. 조건은 `boolean` 식이어야 한다. `if (n = 2)`처럼 대입을 쓰면 값이 `int`이므로 `incompatible types: int cannot be converted to boolean` 컴파일 오류가 난다(C와 달리 `int`에 대한 `=`와 `==` 혼동은 컴파일 단계에서 잡힌다. 단, `boolean` 변수에 대입하는 `if (done = true)`는 대입식의 값이 `boolean`이어서 그대로 컴파일되고 항상 참이 되므로 주의한다).

### 중괄호와 댕글링 else

본문이 한 문장이면 중괄호를 생략할 수 있지만, 이때 `if`에 속하는 것은 바로 다음 한 문장뿐이다.

```java
int n = 5;
int m = 0;
if (n < 3)
    System.out.println("작다");
    m = 1;                       // 들여쓰기와 달리 if에 속하지 않는다
System.out.println(m);           // 출력: 1
```

들여쓰기는 컴파일러에게 아무 의미가 없다. `m = 1;`은 `n < 3`이 거짓이어도 항상 실행된다. 이런 결함을 피하려면 본문이 한 문장이어도 중괄호를 쓴다.

**댕글링 else**는 `if`가 중첩되어 `else`가 어느 `if`에 속하는지 모호해 보이는 상황이다. Java는 `else`를 "짝이 없는 가장 가까운 `if`"에 붙인다(JLS 14.5와 14.9).

```java
int x = 5;
int y = -1;
if (x > 0)
    if (y > 0)
        System.out.println("A");
else
    System.out.println("B");     // 들여쓰기는 바깥 if처럼 보이지만 안쪽 if의 else이다
```

이 조각의 출력은 `B`이다. `x > 0`은 참이고, 안쪽 `y > 0`이 거짓이므로 안쪽 `if`의 `else`가 실행된다. 의도가 "x가 양수가 아니면 B"였다면 안쪽 `if`를 중괄호로 감싸야 한다. 중괄호를 항상 쓰면 이 모호함은 생기지 않는다.

### 중첩 조건과 보호절

조건이 여러 겹 중첩되면 정상 경로가 가장 안쪽에 묻히고 들여쓰기가 깊어진다. **보호절(guard clause)**은 잘못되었거나 예외적인 입력을 먼저 걸러 내고 나머지를 평평하게 이어 쓰는 방식이다. `main` 안에서는 두 가지 도구로 평탄화한다.

1. **조건 결합**: `if (a) { if (b) { ... } }`는 `if (a && b) { ... }`와 같다.
2. **else-if 재배열**: 안쪽 분기의 `else`가 바깥 조건에 대한 반대 경우를 다루고 있다면, 반대 경우를 사슬의 앞쪽으로 올린다. 예제 X04가 이를 보인다.

메서드 안에서는 조기 `return`을 쓰는 것이 보호절의 전형적인 형태이다.

```java
// 설명용 조각: 메서드 정의는 J05에서 다룬다. 여기서는 모양만 본다.
if (age < 0 || age > 120) {
    return "잘못된 나이";      // 예외적인 경우는 여기서 끝낸다
}
// 이후에는 정상 입력이라고 가정하고 쓴다
```

메서드와 `return`은 J05에서 다시 본다. 이 강의에서는 "먼저 걸러 내고 나머지는 평평하게"라는 사고방식만 가져간다.

### 전통적인 switch 문

```java
switch (level) {
    case 1:
        System.out.println("읽기 권한");
        break;
    case 2:
        System.out.println("쓰기 권한");
        break;
    default:
        System.out.println("권한 없음");
}
```

선택자(`level`)를 계산해 일치하는 `case`로 점프하고, `break`나 블록의 끝을 만날 때까지 아래 문장을 계속 실행한다. `break`가 없으면 다음 `case`의 문장도 조건 확인 없이 이어서 실행되는데, 이것이 **fall-through**이다. 일치하는 `case`가 없으면 `default`로 가고, `default`도 없으면 아무것도 실행하지 않는다.

`switch` 블록 전체가 하나의 스코프라는 점도 알아 둔다. 한 `case`에서 선언한 변수가 아래 `case`에서도 이름이 보인다. 그러나 점프해 들어온 경로에 따라 선언 줄의 초기화가 실행되지 않았을 수 있으므로, 다른 `case`에서 값을 읽으면 `variable m might not have been initialized` 오류가 날 수 있다. 변수는 각 `case`를 중괄호로 묶어 가두는 것이 안전하다.

### 화살표 switch와 switch 식

```java
switch (level) {
    case 1 -> System.out.println("읽기 권한");
    case 2 -> System.out.println("쓰기 권한");
    default -> System.out.println("권한 없음");
}
```

`case 레이블 ->` 형태는 일치하는 한 갈래만 실행하고 끝난다. fall-through가 없으므로 `break`도 필요 없다. 화살표 오른쪽에는 식 문장 하나, 블록, 또는 `throw` 문이 올 수 있다(예외 던지기는 J08에서 다룬다). 여러 상수를 한 갈래에 묶을 때는 쉼표를 쓴다: `case 4, 6, 9, 11 -> ...`. 한 `switch` 안에서 화살표 형태와 콜론 형태를 섞어 쓰면 `different case kinds used in the switch` 컴파일 오류가 난다.

**`switch` 식**은 `switch`가 값을 내는 형태이다. 변수에 대입하거나 다른 식의 일부로 쓴다.

```java
int days = switch (month) {
    case 4, 6, 9, 11 -> 30;
    case 2 -> {
        boolean leap = (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
        yield leap ? 29 : 28;       // 블록에서 값을 내는 방법
    }
    default -> 31;
};
```

화살표 오른쪽이 식이면 그 식의 값이 `switch` 식의 값이 된다. 블록이면 안에서 `yield 값;`으로 값을 내야 한다. 콜론 형태로도 `case 1: yield "one";`처럼 쓸 수 있지만 fall-through가 다시 생기므로 새 코드에는 화살표 형태를 쓴다. `yield`는 `switch` 식 안에서만 문장으로 쓰이는 문맥적 키워드이다. `switch` 식의 각 갈래가 내는 값은 그 식이 놓인 자리가 요구하는 타입에 맞아야 한다. `String s = switch (n) { case 2 -> 2; ... };`처럼 `String` 변수에 담는 `switch` 식의 갈래가 `int` 값을 내면 `incompatible types: bad type in switch expression` 오류가 난다(대상 타입을 정하지 않는 `var`에 담으면 서로 다른 타입의 갈래도 컴파일되지만, 결과 타입이 모호해지므로 갈래의 타입은 하나로 맞춘다). `switch` 식 안의 블록에서 `return`으로 바깥 메서드를 끝내거나 `break`, `continue`로 바깥 반복을 빠져나가는 것은 허용되지 않는다(`attempt to return out of a switch expression`).

### 완전성 검사

`switch` **식**은 값을 반드시 만들어야 하므로, 가능한 선택자 값마다 갈래가 있어야 한다. 이를 완전성(exhaustiveness)이라 하고 컴파일러가 검사한다. Java 17에서 선택자가 열거형이 아니면(`int`, `char`, `byte`, `String` 등) `switch` 식에는 `default`가 반드시 있어야 한다. 빠뜨리면 `the switch expression does not cover all possible input values` 오류가 난다. 값을 모두 나열할 수 있는지는 따지지 않는다. `byte` 선택자에 -128부터 127까지 256개 `case`를 모두 써도 `default`가 없으면 같은 오류가 난다(호스트 JDK 17로 확인). 완전성 검사는 `switch` 식에만 적용된다. Java 17의 `switch` **문**은 `default`가 없어도 컴파일된다. 그래서 다음 두 코드는 같은 모양이지만 다르게 취급된다.

```java
switch (n) { case 5 -> System.out.println("5"); }          // 문: 허용된다
String s = switch (n) { case 5 -> "five"; };               // 식: 컴파일 오류
```

열거형(`enum`)을 선택자로 쓰고 모든 상수를 나열하면 `default` 없이도 완전해지는데, 열거형은 J06 이후에 다룬다.

### switch가 받는 타입과 case 레이블

선택자로 쓸 수 있는 타입은 `byte`, `short`, `char`, `int`(와 이들의 래퍼 타입), `String`, 열거형이다. `long`, `float`, `double`, `boolean`은 쓸 수 없다. `long` 변수를 `switch`에 넣으면 Java 17의 javac는 `constant label of type int is not compatible with switch selector type long` 오류를 낸다(이 메시지 앞에 패턴 `switch`가 미리보기 기능이라는 안내가 함께 출력되는데, Java 17에서 그런 경우의 안내이며 해결책은 선택자 타입을 바꾸는 것이다).

`case` 레이블은 **컴파일 타임 상수**여야 한다. 리터럴(`1`, `'a'`, `"stop"`), 그리고 상수식으로 초기화된 `final` 변수(`final int F = 2;`)가 이에 해당한다. 실행해야 값을 아는 변수는 `constant expression required` 오류가 난다. 같은 상수를 두 번 쓰면 `duplicate case label` 오류이다. 컴파일러가 이 모두를 코드를 실행하지 않고 판정한다.

## 동작 원리

### 사슬의 평가 순서

if-else 사슬의 실행은 조건을 위에서 아래로 한 번에 하나씩 평가하는 과정이다. 첫 번째로 참이 된 조건의 블록을 실행하고 사슬 전체를 빠져나온다. 아래 도식은 `score >= 90`, `score >= 80`, `score >= 60`의 사슬이다.

```mermaid
flowchart TD
  S["score 읽기"] --> C1{"score >= 90"}
  C1 -- "참" --> A["A"]
  C1 -- "거짓" --> C2{"score >= 80"}
  C2 -- "참" --> B["B"]
  C2 -- "거짓" --> C3{"score >= 60"}
  C3 -- "참" --> C["C"]
  C3 -- "거짓" --> F["F"]
  A --> E["사슬 다음 문장"]
  B --> E
  C --> E
  F --> E
```

`score = 80`이면 첫 조건이 거짓, 두 번째가 참이어서 `B`로 가고 세 번째 조건은 평가되지 않는다. 경계값 80이 `B`에 속하는 것은 `>=`를 썼기 때문이다. `>`를 쓰면 80은 `C`로 간다. 경계의 소속은 조건의 `>`와 `>=` 선택 하나로 정해진다. 따라서 분기를 만들면 각 경계 바로 위, 경계, 바로 아래 값(89, 90, 91 같은)으로 결과를 확인하는 습관이 필요하다.

조건이 위에서 아래로 평가된다는 사실은 순서를 바꾸면 의미가 달라진다는 뜻이기도 하다. 첫 조건을 `score >= 60`으로 두면 80점도 거기서 참이 되어 사슬이 끝나므로 `>= 80`, `>= 90` 분기는 어떤 입력으로도 실행되지 않는다. 컴파일러는 이런 논리 오류를 경고하지 않는다. 조건이 상수가 아니라서 도달 불가능 여부를 정적으로 알 수 없기 때문이다. 예제 X01이 이 차이를 직접 보인다.

### 분기와 명확한 할당

지역 변수는 읽기 전에 **명확하게 할당(definitely assigned)**되어 있어야 한다는 것이 J02-L02에서 본 규칙이다. 분기가 있으면 컴파일러는 모든 실행 경로를 따라가서 "어느 경로로 오든 이 변수에 값이 들어 있는가"를 정적으로 판정한다(JLS 16장). 판정은 문법 구조에 대한 보수적 규칙이다.

- `if (c) A else B`: `A`가 끝났을 때와 `B`가 끝났을 때 모두 대입되어 있어야 이후에 할당된 것으로 본다.
- `else`가 없는 `if (c) A`: `c`가 거짓인 경로에는 대입이 없으므로, `A` 안에서만 대입한 변수는 `if` 뒤에서 할당되지 않은 것으로 본다.
- `switch` 문: `default`가 없으면 어느 `case`에도 해당하지 않는 경로가 있으므로 할당되지 않은 것으로 본다. 모든 갈래와 `default`가 대입하면 할당된 것이다.
- `switch` 식은 값을 내므로 이 문제가 없다. `String r = switch (...) { ... };`는 완전성 검사가 통과해야만 컴파일되고 `r`은 항상 값을 가진다. 분기마다 대입을 반복하는 것보다 안전하다.

이 판정은 컴파일러가 값을 계산해 알아내는 것이 아니라 구조만 본다. `boolean ok = false; int u; if (ok) u = 1;` 뒤에서 `u`를 읽으면, 사람이 보기에 `ok`가 항상 거짓이라 해도 컴파일러는 "`ok`가 거짓인 경로에서 `u`는 값이 없다"고 보아 오류를 낸다. 묻는 것은 "대입이 모든 경로에서 일어나는가"이고, 어느 경로가 실제로 실행될지는 묻지 않는다. 해결은 변수를 선언할 때 초기화하거나, 모든 분기(`else` 포함)에서 대입하거나, `switch` 식으로 값을 만드는 것이다. 예제 X06이 이 오류를 보인다.

### switch의 실행: 선택, 점프, fall-through

전통적 `switch`는 "선택자를 계산하고, 일치하는 `case`의 위치로 점프하고, 거기서부터 순서대로 실행한다"로 이해하면 정확하다. `case` 레이블은 문장이 아니라 점프 목적지의 이름표이다. 그래서 `break`가 없으면 이름표 아래의 문장이 다음 이름표를 지나쳐 계속 실행된다. 예제 X02의 첫 구간이 `level = 2`에서 "쓰기 권한"과 "관리 권한"을 연속으로 출력하는 것이 이 때문이다. 화살표 형태는 각 갈래가 독립적이므로 점프 후 해당 갈래만 실행하고 `switch` 뒤로 이동한다.

```mermaid
flowchart TD
  V["선택자 계산: level"] --> J{"일치하는 case가 있는가"}
  J -- "case 1" --> L1["읽기 권한"]
  J -- "case 2" --> L2["쓰기 권한"]
  J -- "case 3" --> L3["관리 권한"]
  J -- "없음" --> D["default"]
  L1 -. "전통적 switch: break 없으면 이어서 실행" .-> L2
  L2 -. "전통적 switch: break 없으면 이어서 실행" .-> L3
  L1 --> O["switch 다음 문장"]
  L2 --> O
  L3 --> O
  D --> O
```

점선이 fall-through 경로이다. 화살표 `switch`에는 점선이 없다. 이 점프를 기계어에 가까운 바이트코드로 어떻게 표현하는지(`tableswitch`와 `lookupswitch`)는 [제어 흐름의 내부 동작과 반복 비용](lesson:J03-L04)에서 다룬다.

### 문자열 switch

`String`을 선택자로 쓸 때의 의미는 JLS가 정한다. 선택자와 각 `case`의 문자열을 비교하는 것으로, **내용 비교**이며 **대소문자를 구분**한다. `"Stop"`은 `case "stop"`과 일치하지 않는다. 선택자가 `null`이면 `NullPointerException`이 발생한다. 예제 X07이 이를 보인다. `null`일 수 있는 문자열에 `switch`를 쓰기 전에는 `if (command == null)`로 먼저 처리해야 한다.

javac가 이를 어떻게 구현하는지는 구현 세부사항이다. 현재 javac는 문자열을 `hashCode()`로 먼저 갈라 낸 뒤 `equals`로 최종 확인하는 코드로 바꾼다. 예제 X07의 오류 메시지에 `"String.hashCode()"`가 나타나는 것은 이 변환의 흔적이다. 이 메시지의 문구와 변수 이름(`<local2>`)은 javac와 JDK 버전에 따라 달라질 수 있으므로 의존하지 않는다. 명세가 보장하는 것은 "내용 비교, 대소문자 구분, `null`이면 `NullPointerException`"이다.

## 실행 예제

{{example:J03-L01-X01}}

입력 80에 대해 올바른 사슬은 `B`, 순서가 뒤집힌 사슬은 `C`를 낸다. 뒤집힌 사슬의 첫 조건 `score >= 60`이 80에서 참이어서 곧바로 `C`가 되고, 아래의 `score >= 80` 분기는 도달할 수 없다. 두 사슬은 같은 조건 집합을 가졌지만 의미가 다르다. 사슬에서는 조건의 개수가 아니라 순서가 설계의 일부임을 보여 준다. 또한 80이라는 경계값이 `>=` 때문에 `B`에 속함을 확인한다.

{{example:J03-L01-X02}}

`level = 2`에서 `break`가 없는 첫 구간은 "쓰기 권한"에 이어 "관리 권한"까지 출력한다. `case 2:`로 점프한 뒤 `break`를 만나지 못하고 `case 3:`의 문장까지 내려갔기 때문이다. `break`를 쓴 두 번째 구간과 화살표 형태의 세 번째 구간은 "쓰기 권한"만 출력한다. 결과가 같은 코드라도 화살표 형태는 `break`를 빼먹을 수 있는 기회 자체가 없다. 전통적 `switch`의 fall-through를 의도적으로 쓰는 경우도 있지만, 그 의도는 주석 없이는 읽는 사람에게 결함과 구별되지 않는다.

{{example:J03-L01-X03}}

입력 `2024 2 stop`에 대해 2월이 29일로 계산된다. 2024는 4의 배수이고 100의 배수가 아니므로 윤년이다. `case 2` 갈래만 블록이어서 `yield`로 값을 낸다. `case 4, 6, 9, 11`처럼 쉼표로 묶으면 같은 값을 내는 상수가 한 줄에 정리된다. `default -> -1`은 1~12가 아닌 월을 나타내는 값으로, 완전성 검사를 통과시키는 동시에 잘못된 입력을 표시한다. 오류를 던지는 더 나은 방법은 J08에서 배운다. 문자열 `switch` 식은 `"stop"`과 일치하는 갈래의 `"중지"`를 낸다. 이 값은 내용 비교의 결과이고, 입력이 `Stop`이었다면 대소문자가 달라 `default`로 갔을 것이다.

{{example:J03-L01-X04}}

입력 `20 1`(나이 20, 쿠폰 있음)에 대해 중첩 버전과 평탄화 버전이 모두 "할인 요금"을 낸다. 두 코드는 같은 결정 규칙, 즉 "나이가 범위 밖이면 오류, 7세 미만이면 무료, 쿠폰이 있으면 할인, 아니면 일반"을 구현한다. 중첩 버전은 정상 경로가 세 겹 안쪽에 있고 `else`가 어느 `if`의 것인지 찾으려면 괄호를 맞추어야 한다. 평탄화 버전은 위에서부터 한 줄씩 읽으면 규칙 목록이 된다. 평탄화는 결과를 보존해야 하므로, 바꾼 뒤 경계 입력(나이 -1, 0, 6, 7, 120, 121)을 두 버전에 넣어 비교해야 한다. 평탄화 버전에서 `age < 7`이 `age >= 0`을 따로 검사하지 않는 것은 앞 조건 `age < 0 || age > 120`이 이미 걸렀다는 사슬의 암묵적 가정에 기대기 때문이다. 이 가정 덕분에 코드가 짧아지지만, 조건을 재배열할 때 가장 먼저 깨지는 것도 이 가정이다.

## 오류 예제

{{example:J03-L01-X05}}

컴파일 결과는 다음과 같다.

```
src/Main.java:4: error: the switch expression does not cover all possible input values
        String name = switch (level) {
                      ^
1 error
```

`level`은 `int`이므로 가능한 값이 40억 개가 넘는데 `case`는 1과 2뿐이다. `switch` 식은 어떤 값에서도 결과를 내야 하므로 컴파일러가 거부한다. `level = 3`이 실행되면 안 되는 상황이라고 코드를 쓴 사람이 믿더라도 컴파일러는 그 믿음을 검증하지 못한다. 수정은 `default -> "알 수 없음";`을 추가하는 것이다. 어떤 값이 와도 되는 `default`를 두면 오류는 사라지지만, 입력이 잘못되었다는 사실이 "알 수 없음"이라는 평범한 결과로 흡수된다는 점은 설계로 판단해야 한다. 정말 도달해서는 안 되는 경우라면 `default`에서 예외를 던지는 것이 맞고, 이는 J08에서 다룬다.

{{example:J03-L01-X06}}

컴파일 결과는 다음과 같다.

```
src/Main.java:11: error: variable result might not have been initialized
        System.out.println(result);
                           ^
1 error
```

`if (score >= 60)`에 `else`가 없어서, 60점 미만이면 `result`에 값이 없는 채로 읽게 되는 경로가 있다. 입력이 70이라 실제로는 대입이 일어나더라도, 컴파일러는 모든 경로를 구조로만 판정하므로 오류가 난다. 메시지가 가리키는 곳은 변수를 읽는 줄(11번째 줄)이지 선언 줄이 아니다. 수정 방법은 세 가지이다. `else { result = "불합격"; }`로 모든 경로에서 대입하거나, `String result = "불합격";`으로 선언 시 기본값을 주고 조건이 참일 때 덮어쓰거나, `String result = score >= 60 ? "합격" : "불합격";`처럼 식으로 값을 만든다. 세 가지 중 어떤 값이 "기본"인지가 문제의 의미에 있다면 `else`를 명시적으로 쓰는 쪽이 의도를 드러낸다.

{{example:J03-L01-X07}}

`명령 처리 시작`이 출력된 뒤 `switch (command)` 줄에서 다음 예외가 발생해 프로그램이 종료된다.

```
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.hashCode()" because "<local2>" is null
	at Main.main(Main.java:5)
```

`command`가 `null`이라 선택자를 평가하는 시점에 `NullPointerException`이 발생한다. `case "start"`나 `default`가 있어도 `null`을 대신 받아 주지 않는다. `"명령 처리 끝"`은 출력되지 않는다. 메시지에 `String.hashCode()`와 `<local2>`가 나오는 것은 javac가 만든 코드의 흔적이라 JDK와 컴파일 방식에 따라 달라지는 부분이다. 문제의 본질은 `null`을 `switch`에 넣었다는 것이다. 외부 입력이나 다른 계산의 결과가 `null`일 수 있다면 `switch` 앞에서 `if (command == null)`로 처리한다. `null` 검사에는 `==`를 쓴다는 점에 주의한다. 문자열의 내용 비교는 J04에서 다룬다.

## 흔한 오해와 실패 원인

**오해 1. "`if`를 여러 개 나열하는 것과 `else if` 사슬은 같다."**
서로 독립인 `if`는 각각 평가된다. 점수 95에 대해 `if (score >= 90) A`, `if (score >= 80) B`를 따로 쓰면 A와 B가 모두 실행된다. 사슬은 앞 조건이 거짓일 때만 다음을 본다. 둘 중 무엇이 필요한지는 "조건이 서로 배타적인가"로 정한다.

**오해 2. "조건 순서는 결과와 무관하다."**
조건이 서로 배타적이면 순서가 결과를 바꾸지 않지만, 범위처럼 겹치는 조건을 사슬로 쓰면 순서가 의미를 정한다. 순서를 바꾼 뒤 항상 같은 결과가 나오는지 경계값으로 확인한다.

**오해 3. "들여쓰기가 맞으면 `if`의 본문이다."**
컴파일러는 들여쓰기를 보지 않는다. 중괄호 없는 `if`의 본문은 다음 한 문장이다. 중괄호를 항상 쓰고, 들여쓰기는 편집기의 자동 정렬에 맡긴다.

**오해 4. "`switch`는 `break`가 없어도 해당 `case`만 실행한다."**
전통적 `switch`는 `break`가 없으면 아래로 계속 실행한다. 화살표 형태는 `break`가 필요 없다. 코드를 읽을 때는 어느 형태인지 먼저 구별한다.

**오해 5. "`switch`에 `long`이나 실수도 쓸 수 있다."**
쓸 수 있는 타입은 정수 계열(`byte`, `short`, `char`, `int`와 래퍼), `String`, 열거형이다. `long`이 필요하면 범위를 `if`로 나누거나 `int`로 안전하게 줄일 수 있는지 먼저 확인한다.

**오해 6. "`switch`의 `default`는 항상 맨 아래에 있어야 한다."**
위치는 자유이다. 다만 전통적 `switch`에서 `default`가 중간에 있으면 fall-through와 겹쳐 읽기 어려워지므로 마지막에 둔다.

**오해 7. "문자열 `switch`는 `==`처럼 참조를 비교한다."**
내용을 비교한다. 이 동작을 만드는 방법(해시코드를 쓰는지, 순차 비교인지)은 구현이고, 프로그램이 의존할 것은 "내용 비교, 대소문자 구분, `null`이면 예외"뿐이다.

**실패 원인 점검 순서.** 분기 결과가 이상할 때는 먼저 입력 하나를 정해 사슬의 조건을 위에서 아래로 손으로 평가한다. 처음 참이 되는 조건이 의도한 조건인지 본다. 다음으로 경계값(`>`와 `>=`)과 중괄호를 점검하고, `switch`에서는 `break`와 `default`를 본다. 컴파일 오류는 메시지가 가리키는 줄이 "읽은 줄"인지 "선언한 줄"인지부터 구별한다.

## 실무 적용과 한계

실무에서 분기는 요금 계산, 상태에 따른 처리, 요청 종류별 처리, 입력 검증처럼 거의 모든 곳에 나온다. 보호절 스타일로 입력 검증을 앞에 몰아 두고 나머지를 평평하게 쓰는 것은 코드 리뷰에서 가장 자주 권해지는 개선 중 하나이다. 중첩이 3단계를 넘으면 일단 평탄화를 고민한다. 요청 종류나 상태 코드처럼 "하나의 값에 따라 갈리는" 코드는 화살표 `switch` 식이 적합하다. 값을 변수에 바로 담고, 완전성 검사로 새 경우가 추가될 때 빠뜨린 처리를 컴파일 시점에 알 수 있다는 것이 큰 장점이다.

반대로 한계도 있다. 조건이 범위나 복합 조건이면 `switch`는 맞지 않고, 갈래가 수십 개로 늘어난 `switch`나 `if` 사슬은 그 자체로 설계가 흔들린다는 신호이다. 이후 객체지향 단원에서 다형성이나 표 기반 조회로 분기를 줄이는 방법을 배운다. 완전성 검사는 `default`를 쓰는 순간 약해진다. `default`가 모든 새로운 경우를 조용히 삼키기 때문이다. 열거형을 쓰는 단원(J06 이후)에서는 `default` 없이 모든 상수를 나열해 컴파일러가 누락을 알려 주게 하는 기법을 배운다. 마지막으로, 평탄화는 정확성을 바꾸지 않는 리팩터링이어야 하므로 반드시 경계 입력으로 전후를 비교하고, 가능하면 [J03-E06](exercise:J03-E06)처럼 테스트로 보존을 확인한다.

## 자기 설명 확인 문제

**Q1.** 점수를 등급으로 나누는 사슬에서 `if (score >= 60)`을 맨 위에 두면 왜 `B`와 `A` 분기가 실행되지 않는가? 컴파일러는 왜 이를 알려 주지 않는가?

<details><summary>모범 설명 보기</summary>

사슬은 위에서부터 조건을 평가해 처음 참이 되는 분기만 실행한다. 80점이나 95점은 `score >= 60`이 참이므로 첫 분기에서 끝나고 아래 조건은 평가되지 않는다. 즉 `>= 80`, `>= 90` 분기는 어떤 입력으로도 실행되지 않는다. 컴파일러는 조건이 상수가 아니라 실행 중에야 값이 정해지는 변수에 의존하므로 어느 분기가 도달 불가능한지 판정하지 못하고, 문법적으로는 올바른 코드이므로 오류도 내지 않는다. 그래서 조건을 좁은 범위부터 쓰는 것은 사람의 책임이고, 경계값 입력으로 확인해야 한다.

</details>

**Q2.** `int x = 5; int y = -1;`일 때 아래 코드는 무엇을 출력하는가? 들여쓰기와 결과가 다른 이유는 무엇이고 어떻게 고치는가?

```java
if (x > 0)
    if (y > 0)
        System.out.println("A");
else
    System.out.println("B");
```

<details><summary>모범 설명 보기</summary>

`B`를 출력한다. Java는 `else`를 짝이 없는 가장 가까운 `if`에 붙이므로 이 `else`는 안쪽 `if (y > 0)`의 것이다. `x > 0`은 참이고 `y > 0`이 거짓이라 안쪽의 `else`가 실행된다. 들여쓰기는 컴파일러에게 의미가 없어서 바깥 `if`의 `else`처럼 보이는 것은 착시이다. 안쪽 `if`를 `{ }`로 감싸면 `else`가 바깥 `if`에 붙고, 항상 중괄호를 쓰면 이 모호함이 생기지 않는다.

</details>

**Q3.** `level = 2`일 때 `break` 없는 `switch` 문이 "쓰기 권한"과 "관리 권한"을 둘 다 출력하는 이유는? 화살표 `switch`는 이 문제를 어떻게 없애는가?

<details><summary>모범 설명 보기</summary>

전통적 `switch`에서 `case`는 점프 목적지의 이름표일 뿐이어서, 일치하는 이름표로 점프한 뒤 `break`나 블록 끝을 만날 때까지 아래 문장을 순서대로 실행한다. `case 2:`로 점프해 "쓰기 권한"을 출력하고 `break`가 없으므로 `case 3:`의 문장도 이어서 실행된다. 화살표 형태는 각 갈래를 하나의 독립된 단위로 정의해 일치한 갈래만 실행하고 `switch`를 끝낸다. `break`를 빼먹을 방법 자체가 없어서 이 결함이 구조적으로 사라진다.

</details>

**Q4.** `switch` 식에서 `default`를 빼면 왜 컴파일 오류인가? 같은 모양의 `switch` 문은 왜 괜찮은가?

<details><summary>모범 설명 보기</summary>

`switch` 식은 값을 내는 식이어서 어떤 선택자 값에서도 결과 값이 있어야 한다. Java 17은 열거형이 아닌 선택자(`int` 등)의 `switch` 식에 `default`가 있어야 이 조건이 충족된다고 정하므로, `default`가 없으면 컴파일러가 `the switch expression does not cover all possible input values`로 거부한다. `switch` 문은 값을 만들 필요가 없고, 일치하는 갈래가 없으면 아무것도 하지 않고 지나가면 된다. 따라서 Java 17에서는 `default` 없이도 컴파일된다. 단, 문 형태에서는 변수 대입을 `case`에서 해 둔 경우 `default`가 없으면 명확한 할당 검사에서 걸릴 수 있다.

</details>

**Q5.** 입력이 70이어서 실행 중에는 `result = "합격"`이 항상 실행되는데도 `if (score >= 60) { result = "합격"; }` 뒤에서 `result`를 읽으면 컴파일 오류가 나는 이유는?

<details><summary>모범 설명 보기</summary>

컴파일러는 실행하지 않고 코드 구조만으로 모든 경로에서 변수에 값이 대입되는지를 판정한다(명확한 할당). `else`가 없는 `if`는 조건이 거짓인 경로에 대입이 없으므로, 그 경로를 따라온 경우 `result`는 초기화되지 않았다. 실행 중에 입력이 어떤 값이 될지는 컴파일 시점에 알 수 없으므로 조건이 거짓일 가능성을 배제하지 않는다. 그래서 `else`에서 대입하거나, 선언할 때 초기값을 주거나, 조건 연산자나 `switch` 식으로 값을 만들어 모든 경로에서 값이 있게 만들어야 한다.

</details>

## 관련 실습

- [J03-E02 switch 식으로 택배 요금 계산](exercise:J03-E02): 화살표 `switch` 식과 조건문으로 요금을 계산하고, 정의되지 않은 등급과 지역을 명세된 값으로 처리한다. 이 강의의 `switch` 식, `yield`, `default` 처리를 그대로 쓴다.
- [J03-E06 깊게 중첩된 조건문 평탄화](exercise:J03-E06): 4단계 이상 중첩된 조건문을 보호절과 `switch` 식으로 평탄화하되 모든 입력에서 결과를 보존한다. 평탄화 전후를 경계 입력으로 비교하는 습관이 필요하다.

권장 순서는 E02로 `switch` 식을 직접 써 본 뒤 E06으로 기존 코드를 고치는 것이다. E06이 막히면 조건을 하나씩 입력 표로 적어 어떤 입력이 어느 분기로 가는지 먼저 정리한다. 다음 강의는 [반복문과 반복 불변식](lesson:J03-L02)이며, 이어서 [break, continue, 중첩 반복](lesson:J03-L03)과 [제어 흐름의 내부 동작과 반복 비용](lesson:J03-L04)을 배운다.

## 참고 자료

- [The Java Language Specification, Java SE 17, 14.9 The if Statement](https://docs.oracle.com/javase/specs/jls/se17/html/jls-14.html#jls-14.9): `if` 문의 정의와 `else`의 결합 규칙.
- [The Java Language Specification, Java SE 17, 14.11 The switch Statement](https://docs.oracle.com/javase/specs/jls/se17/html/jls-14.html#jls-14.11): 선택자 타입, `case` 레이블의 조건, 문자열 선택자의 의미.
- [The Java Language Specification, Java SE 17, 15.28 switch Expressions](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.28): `switch` 식의 값, `yield`, 완전성.
- [The Java Language Specification, Java SE 17, Chapter 16. Definite Assignment](https://docs.oracle.com/javase/specs/jls/se17/html/jls-16.html): 분기에서 변수가 명확하게 할당되는 규칙.
- [JEP 361: Switch Expressions](https://openjdk.org/jeps/361): 화살표 `switch`와 `switch` 식이 표준이 된 배경.
