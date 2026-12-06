---
id: J04-L01
unit: J04
title: 배열의 선언, 생성, 순회
order: 1
summary: 배열 타입과 배열 객체를 구분하고, new와 초기화 식, 기본값, length, 인덱스 범위 검사와 ArrayIndexOutOfBoundsException, for와 향상된 for의 차이를 메모리 관점에서 정리한다.
objectives:
  - 배열 변수의 선언, 배열 객체의 생성, 원소의 초기화를 서로 다른 단계로 구분해 설명한다
  - new와 초기화 식으로 만든 배열의 길이와 원소 기본값을 예측한다
  - 인덱스 범위 검사가 언제 어떤 예외로 나타나는지 설명하고 off-by-one 결함을 수정한다
  - 인덱스 for와 향상된 for의 차이를 원소 복사 관점에서 설명하고 상황에 맞게 선택한다
prerequisites: [J03]
estimated_minutes: 45
related_exercises: [J04-E02]
examples: [J04-L01-X01, J04-L01-X02, J04-L01-X03]
references:
  - {title: "The Java Language Specification, Java SE 17, Chapter 10. Arrays", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-10.html"}
  - {title: "The Java Language Specification, Java SE 17, Chapter 4. Types, Values, and Variables", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-4.html"}
  - {title: "The Java Language Specification, Java SE 17, Chapter 15. Expressions", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html"}
  - {title: "The Java Tutorials: Arrays", url: "https://docs.oracle.com/javase/tutorial/java/nutsandbolts/arrays.html"}
  - {title: "Java SE 17 API: ArrayIndexOutOfBoundsException", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/ArrayIndexOutOfBoundsException.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 배열 변수를 선언하는 것, 배열 객체를 만드는 것, 원소에 값을 넣는 것이 서로 다른 단계임을 설명한다.
- `new`와 초기화 식으로 만든 배열의 길이와 원소 기본값을 코드를 보고 예측한다.
- 인덱스 범위 검사가 언제, 어떤 예외로 나타나는지 설명하고 `<=`와 `<`를 혼동한 반복문을 고친다.
- 인덱스 `for`와 향상된 `for`의 차이를 "원소의 복사본"이라는 관점에서 설명하고 상황에 맞게 고른다.

## 선수 지식

- J03에서 다룬 `for`, `while`, 조건식, 반복 불변식. 이 강의의 순회 코드는 모두 그 내용 위에서 쓴다.
- J02에서 다룬 기본형 8종과 지역 변수가 스택 프레임에 놓인다는 사실. 기본형 변수는 값을 직접 담는다는 점이 이 강의의 대비 기준이 된다.
- 객체와 참조는 이 강의에서 필요한 만큼만 쓴다. 참조 변수와 힙 객체의 관계는 [참조와 메모리 구조: 별칭과 복사](lesson:J04-L02)에서 본격적으로 다룬다.

알고리즘 문제 풀이에서 배열을 많이 써 봤더라도, 이 강의는 "왜 인덱스 오류가 그 시점에 그 예외로 나타나는가"와 "배열 변수가 정확히 무엇을 담고 있는가"를 설명할 수 있게 만드는 데 초점을 둔다.

## 개념과 배경

### 정의

배열(array)은 같은 타입의 원소를 고정된 개수만큼 연속된 번호(인덱스)로 접근할 수 있게 묶은 객체이다. 이 정의에서 세 가지를 구분해야 한다.

1. **배열 타입**: `int[]`, `String[]`처럼 "원소 타입 + `[]`"로 쓰는 타입이다. 변수의 타입으로 쓰인다.
2. **배열 객체**: `new int[3]`을 실행할 때 런타임에 만들어지는, 실제 원소 3개를 가진 객체이다.
3. **배열 변수**: `int[] a`처럼 선언한 변수이다. 배열 객체 자체가 아니라 배열 객체를 가리키는 **참조**를 담는다.

Java 언어 명세(JLS 10장)는 배열이 객체라고 정한다. 배열 객체는 `Object`의 모든 메서드를 쓸 수 있고, 길이는 객체가 만들어질 때 정해져 이후 바뀌지 않는다. 이 세 가지(명세가 보장하는 사실)는 이후 모든 내용의 전제이다.

### 존재 이유

변수를 `score1`, `score2`, `score3`처럼 따로 선언하면 학생 수가 바뀔 때마다 코드를 고쳐야 하고, 반복문으로 일괄 처리할 수 없다. 배열은 "이름 하나와 번호"로 여러 값을 다루게 해서 개수가 코드가 아닌 데이터에 의해 결정되게 한다. 길이가 고정이고 원소 타입이 같다는 제약은 단점이면서 동시에 이점이다. 원소 크기가 같으니 `i`번째 원소의 위치를 곱셈과 덧셈만으로 구할 수 있고, 따라서 인덱스 접근이 원소 개수와 무관하게 상수 시간에 끝난다. 다만 이 "연속된 메모리"는 일반적인 JVM 구현에서의 이야기이고, 명세가 메모리 배치를 약속하는 것은 아니다. 명세가 약속하는 것은 인덱스로 원소를 읽고 쓸 수 있다는 의미 규칙뿐이다.

## 문법과 사용법

### 선언

```java
int[] scores;        // 권장: 타입에 []를 붙인다
int values[];        // 문법상 허용되지만 C 스타일이므로 쓰지 않는다
```

이 줄은 참조 변수를 하나 만들 뿐 배열 객체를 만들지 않는다. 지역 변수라면 값을 대입하기 전에 읽는 순간 컴파일 오류(`variable scores might not have been initialized`)가 난다. 선언에는 길이를 쓰지 않는다. `int[3] scores;`는 문법 오류이다. 길이는 배열 객체의 속성이지 배열 타입의 일부가 아니기 때문이다.

### 생성

```java
int[] scores = new int[5];             // 길이 5, 원소는 모두 0
String[] names = new String[2];        // 길이 2, 원소는 모두 null
int[] empty = new int[0];              // 길이 0인 배열도 유효하다
```

`new 원소타입[길이]`에서 길이는 `int`로 평가되는 식이면 되고, 상수일 필요가 없다. `int n = readCount(); new int[n]`처럼 실행 중에 정해도 된다. 길이가 음수이면 `NegativeArraySizeException`이 발생한다.

### 초기화 식

```java
int[] scores = {80, 95, 70, 88};               // 선언과 함께일 때만 가능한 축약형
int[] again = new int[] {80, 95, 70, 88};      // 어디서든 쓸 수 있는 일반형
scores = new int[] {1, 2, 3};                  // 이미 선언된 변수에 대입할 때는 일반형
```

중괄호만 쓰는 축약형은 변수 선언문 안에서만 허용된다. `scores = {1, 2, 3};`처럼 선언 이후의 대입문에 쓰면 javac가 `illegal start of expression` 같은 구문 오류를 낸다. 초기화 식의 원소 개수가 곧 배열 길이이고, 길이를 따로 쓰면(`new int[3] {1, 2, 3}`) 오류이다.

### 길이와 접근

```java
int n = scores.length;       // 괄호가 없다: length는 메서드가 아니라 필드이다
int first = scores[0];       // 첫 원소
int last = scores[scores.length - 1];
scores[2] = 75;              // 원소 쓰기
```

`length`는 배열 객체에 속한 `final` 필드이다. 문자열의 `length()`는 메서드이므로 둘을 혼동해 `scores.length()`나 `text.length`를 쓰면 컴파일 오류가 난다. 인덱스는 0부터 시작하고 유효 범위는 `0`부터 `length - 1`까지이다. 인덱스 식은 `int`로 승격되는 타입(`byte`, `short`, `char`, `int`)이어야 하며 `long` 인덱스는 컴파일 오류(`possible lossy conversion from long to int`)이다.

### 순회

```java
for (int i = 0; i < scores.length; i++) {   // 인덱스 for
    System.out.println(scores[i]);
}

for (int s : scores) {                       // 향상된 for
    System.out.println(s);
}
```

두 형태는 용도가 다르다. 인덱스가 필요한 일(원소를 바꾸기, 이웃 원소 비교, 역순 순회, 일부 구간만 순회)은 인덱스 `for`로 쓰고, 처음부터 끝까지 읽기만 하면 되는 일은 향상된 `for`가 더 짧고 인덱스 실수가 없다. 어느 쪽을 쓸지는 아래 "동작 원리"에서 설명하는 복사 규칙이 결정한다.

## 동작 원리

### 변수와 객체의 분리

다음 두 줄이 실행될 때 일어나는 일을 단계로 나누어 본다.

```java
int[] a = new int[3];
a[0] = 5;
```

javac는 이 코드를 바이트코드로 번역한다. `javap -c`로 확인하면 `main` 메서드에서 이런 명령이 나온다(`a`는 지역 변수 슬롯 1번이다).

```
0: iconst_3          // 길이 3을 피연산자 스택에 올린다
1: newarray int      // 길이 3인 int 배열 객체를 만들고 그 참조를 스택에 올린다
3: astore_1          // 스택의 참조를 지역 변수 a(슬롯 1)에 저장한다
4: aload_1           // a가 가리키는 배열 참조를 스택에 올린다
5: iconst_0
6: iconst_5
7: iastore           // 배열의 인덱스 0에 5를 저장한다
```

`newarray`가 만든 객체를 가리키는 값이 `astore_1`로 지역 변수에 저장된다. 즉 지역 변수 `a`가 담는 것은 원소 3개가 아니라 배열 객체를 가리키는 참조 하나이다. 기본형 변수 `int n = 5;`가 슬롯에 값 5를 직접 담는 것과 대비된다.

```mermaid
flowchart LR
  subgraph Stack["스택: main 메서드의 프레임"]
    A["a (참조)"]
  end
  subgraph Heap["힙"]
    subgraph Obj["int 배열 객체, length = 3"]
      E0["[0] = 5"]
      E1["[1] = 0"]
      E2["[2] = 0"]
    end
  end
  A --> Obj
```

스택 프레임의 참조 변수 `a`가 힙의 배열 객체를 가리킨다. 이 그림은 개념 모형이다. 객체가 힙에 놓인다는 것은 JVM 명세가 정한 런타임 데이터 영역의 구분이지만, 객체 헤더의 크기나 원소가 놓이는 정렬 방식, 참조의 실제 표현(HotSpot은 압축 참조를 쓸 수 있다)은 구현 세부사항이다. JIT 컴파일러가 탈출 분석으로 작은 배열을 아예 힙에 만들지 않고 최적화하는 경우도 있지만, 프로그램이 관찰할 수 있는 의미는 위 모형과 같아야 한다.

### 기본값 초기화

`new int[3]`이 만든 원소는 쓰레기 값이 아니라 타입의 기본값으로 채워진다. 이것은 명세가 보장한다(JLS 4.12.5, 15.10.2).

| 원소 타입 | 기본값 |
|---|---|
| `byte`, `short`, `int`, `long` | `0` |
| `float`, `double` | `0.0` |
| `char` | `'\u0000'` (널 문자) |
| `boolean` | `false` |
| 모든 참조 타입 | `null` |

C 언어의 초기화되지 않은 배열과 가장 크게 다른 점이다. 지역 변수는 초기화 없이 읽을 수 없지만(컴파일러가 막는다), 배열 원소는 객체의 일부이므로 항상 기본값이 보장된다. 참조 타입 배열(`String[]`)의 원소는 문자열이 아니라 `null`이라는 점에 주의한다. `names[0].length()`는 `NullPointerException`을 낸다.

### 인덱스 범위 검사

배열 원소에 접근하는 모든 식(`a[i]`)은 실행 시점에 `0 <= i < a.length`를 검사하고, 범위를 벗어나면 `ArrayIndexOutOfBoundsException`을 던진다. 이 검사는 명세가 요구하는 동작이다. 메모리 안전성의 근거이며, C에서처럼 배열 밖 메모리를 조용히 읽거나 덮어쓰는 일이 Java에서는 일어나지 않는다. 바이트코드에서 `iaload`, `iastore` 같은 배열 접근 명령이 이 검사를 포함한다.

컴파일러는 인덱스 값을 대부분 알 수 없으므로 범위 오류를 컴파일 시점에 잡지 않는다. `a[3]`처럼 상수여도 마찬가지로 컴파일은 되고 실행 시점에 예외가 된다. 이 검사에는 비용이 따르지만 JIT 컴파일러가 반복문의 범위를 분석해 불필요한 검사를 제거하는 경우가 많다. 그렇더라도 제거는 최적화일 뿐이고, 관찰 가능한 동작(범위를 벗어나면 예외)은 달라지지 않는다.

예외 메시지는 JDK 11 이후 `Index 3 out of bounds for length 3`처럼 어떤 인덱스가 어떤 길이의 배열에 쓰였는지를 알려 준다. 메시지의 정확한 문구는 JDK 구현에 속하므로, 테스트에서는 예외 타입을 기준으로 삼는 편이 안전하다.

### 향상된 for의 복사 규칙

`for (int v : values)`는 대략 다음과 같이 번역된다고 생각하면 된다.

```java
for (int i = 0; i < values.length; i++) {
    int v = values[i];   // 원소를 지역 변수 v로 복사한다
    // 본문
}
```

`v`는 원소 자체가 아니라 그 값의 복사본이다. 그래서 `v = v * 10;`은 배열을 바꾸지 못한다. 원소가 기본형이면 값이 복사되고, 원소가 참조 타입이면 참조 값이 복사된다. 후자의 경우 `v`가 가리키는 객체의 내용을 바꾸는 것은 가능하지만 `v`에 새 객체를 대입해도 배열 원소는 바뀌지 않는다. 이 차이는 [다음 강의](lesson:J04-L02)에서 더 자세히 다룬다.

## 실행 예제

{{example:J04-L01-X01}}

이 예제의 출력은 세 가지를 확인해 준다. 첫째, `new`로 만든 `int`, `boolean`, `double`, `String` 배열의 원소가 각각 `0`, `false`, `0.0`, `null`이다. 쓰레기 값은 없다. 둘째, 초기화 식 `{80, 95, 70, 88}`의 길이가 4이다. 셋째, 합이 80 + 95 + 70 + 88 = 333이고 마지막 원소는 `scores[scores.length - 1]`로 접근한다. 마지막 인덱스를 `3`으로 하드코딩하지 않고 `length - 1`로 쓰면 배열 길이가 바뀌어도 코드가 유지된다.

{{example:J04-L01-X02}}

첫 번째 출력이 `[1, 2, 3]`으로 변하지 않은 것이 핵심이다. 향상된 `for`의 `v`에 10을 곱해 대입했지만 `v`는 복사본이므로 배열은 그대로이다. 인덱스 `for`에서 `values[i] = values[i] * 10`으로 직접 쓰면 `[10, 20, 30]`이 된다. 마지막 순회는 읽기만 하므로 향상된 `for`가 간결하다. 정리하면 "읽기 전용 전체 순회는 향상된 for, 원소를 바꾸거나 인덱스가 필요하면 인덱스 for"이다.

## 오류 예제

{{example:J04-L01-X03}}

실행하면 `i = 0`부터 `i = 3`까지 출력되고, `i = 3`에서 `data[3]`을 읽는 순간 다음 예외로 종료된다.

```
Exception in thread "main" java.lang.ArrayIndexOutOfBoundsException: Index 3 out of bounds for length 3
	at Main.main(Main.java:8)
```

메시지는 세 가지 정보를 준다. 예외 타입(`ArrayIndexOutOfBoundsException`), 문제의 인덱스(`3`), 배열의 길이(`3`). 스택 트레이스의 `Main.java:8`은 예외가 발생한 줄이다. 길이 3인 배열의 유효 인덱스는 0, 1, 2이므로 조건 `i <= data.length`가 한 번 더 반복을 허용한 것이 원인이다. 이를 off-by-one 결함이라 부른다. 수정은 조건을 `i < data.length`로 바꾸는 것이다. 반복 불변식으로 설명하면 "반복 시작 시 `0 <= i < data.length`이어야 `data[i]`가 유효하다"인데 `<=`는 `i == data.length`일 때도 본문에 진입시켜 이 불변식을 깬다.

두 가지를 더 읽어 두자. 예외가 발생하기 전에 `i = 3`이 출력되었으므로 출력 직후의 접근에서 실패했음을 알 수 있다. 또 예외는 컴파일이 아닌 실행 중에 발생했다. 이 예제의 코드는 javac가 아무 경고 없이 컴파일한다.

## 흔한 오해와 실패 원인

**오해 1. "배열 변수에 배열이 들어 있다."**
배열 변수가 담는 것은 배열 객체를 가리키는 참조이다. 이 오해는 이 강의에서는 큰 문제를 일으키지 않지만, 대입이나 메서드 인자 전달에서 원소가 복사될 것이라는 잘못된 예측으로 이어진다. 다음 강의의 중심 주제이다.

**오해 2. "생성한 배열의 원소는 쓰레기 값일 수 있다."**
C의 `malloc`과 혼동한 것이다. Java에서 배열 원소는 항상 기본값으로 초기화된다. 반대로 지역 변수는 기본값이 없어서 초기화 전에 읽으면 컴파일 오류이다. 배열 변수(지역 변수)와 배열 원소는 규칙이 다르다.

**오해 3. "String 배열을 만들면 빈 문자열로 채워진다."**
참조 타입 배열의 원소는 `null`이다. `new String[2]`의 원소를 바로 `.length()`로 쓰면 `NullPointerException`이다. 먼저 원소에 문자열을 대입해야 한다.

**오해 4. "배열 길이는 나중에 늘릴 수 있다."**
길이는 생성 시점에 고정되고 바꿀 수 없다. 크기가 필요하면 더 큰 새 배열을 만들어 원소를 옮긴다(이 방식은 다음 강의의 `Arrays.copyOf`가 담당한다). 가변 길이 컬렉션(`ArrayList`)은 내부적으로 이 방식을 사용한다.

**오해 5. "`length`와 `length()`는 같은 것이다."**
배열은 필드 `length`, `String`은 메서드 `length()`이다. 둘을 섞으면 컴파일 오류가 난다.

**오해 6. "향상된 for로 원소를 수정할 수 있다."**
기본형 배열에서는 불가능하다. 반복 변수는 복사본이기 때문이다. 이 오해가 만드는 결함은 컴파일 오류가 아니라 "아무 일도 일어나지 않는" 조용한 논리 오류라서 발견이 어렵다.

**실패 원인 점검 순서.** `ArrayIndexOutOfBoundsException`을 만나면 메시지의 인덱스와 길이를 먼저 읽는다. 인덱스가 길이와 같으면 거의 항상 `<=` 또는 `length` 대신 `length + 1` 같은 경계 실수이다. 인덱스가 음수이면 `i - 1`처럼 앞 원소를 참조하는 코드가 `i = 0`에서 실행되었는지 본다. 인덱스가 크게 벗어나면 다른 배열의 길이를 기준으로 반복하고 있지는 않은지, 입력 데이터가 가정과 다른지 의심한다. 경계 입력(빈 배열, 길이 1)을 직접 넣어 보는 습관이 가장 효과적이다. 빈 배열에서 `scores[0]`을 읽거나 최댓값을 `scores[0]`으로 초기화하는 코드는 길이 0일 때 곧바로 실패한다.

## 실무 적용과 한계

실무에서 배열은 두 곳에서 자주 만난다. 하나는 `main(String[] args)`나 바이트·문자 버퍼처럼 API가 요구하는 형태이고, 다른 하나는 성능이 중요한 자리의 기본형 데이터 묶음이다. `int[]`는 박싱 없이 값을 담으므로 `List<Integer>`보다 메모리를 덜 쓰고 빠르다. 알고리즘 문제 풀이에서 배열을 쓰던 경험이 그대로 적용되는 영역이다.

한계도 분명하다. 길이를 바꿀 수 없고, 원소 삽입·삭제에 도구가 없으며, `toString`과 `equals`가 내용 기준으로 재정의되어 있지 않다(`System.out.println(array)`는 `[I@` 뒤에 해시코드가 붙은 문자열을 내며 실행마다 달라질 수 있다). 업무 코드에서 개수가 변하는 데이터는 `ArrayList` 같은 컬렉션이 보통 더 적합하고, 배열은 고정 크기이거나 성능이 중요한 곳에 쓴다. 배열 내용을 출력하려면 `java.util.Arrays.toString(array)`를 쓴다(이 강의의 예제도 그렇게 했다. `Arrays`는 이 강의에서 주어진 형태로 쓰며 계약은 [L03](lesson:J04-L03)에서 정리한다).

주의할 점을 정리한다.

- 반복 상한은 `length`로 표현하고 상수를 하드코딩하지 않는다.
- 빈 배열(`length == 0`)은 정상 입력일 수 있다. 첫 원소를 가정하는 코드는 이 경우를 따로 처리한다.
- 참조 타입 배열은 원소가 `null`일 수 있다는 점을 잊지 않는다.
- 아주 큰 길이를 요청하면 메모리 부족(`OutOfMemoryError`)이 발생할 수 있다. 배열 길이의 상한은 `int` 범위이고, 실제 가능한 최댓값은 JVM 구현과 설정에 따라 더 작다.

## 자기 설명 확인 문제

**Q1.** `int[] a;`만 선언하고 `a[0] = 1;`을 실행하면 왜 안 되는가? 어떤 단계에서 어떤 오류가 나는가?

<details><summary>모범 설명 보기</summary>

`int[] a;`는 배열 객체를 가리킬 참조 변수를 만들 뿐 배열 객체를 만들지 않는다. 지역 변수라면 값을 대입하기 전에 읽는 것을 컴파일러가 막으므로 `a[0] = 1;`은 컴파일 단계에서 "might not have been initialized" 오류가 된다. 필드로 선언했다면 기본값 `null`이 들어 있어 컴파일은 되지만 실행 시 `NullPointerException`이 난다. 어느 쪽이든 `new int[n]`이나 초기화 식으로 배열 객체를 만들고 그 참조를 변수에 대입해야 원소에 접근할 수 있다.

</details>

**Q2.** `new int[3]`의 원소가 쓰레기 값이 아니라 0인 이유는 무엇이며, 이것은 명세의 보장인가 구현의 세부사항인가?

<details><summary>모범 설명 보기</summary>

Java 언어 명세가 배열 생성 시 각 원소를 타입의 기본값으로 초기화하라고 정하기 때문이다. 따라서 명세의 보장이며 어떤 JVM에서도 같다. 메모리를 0으로 채우는 구체적 방식은 구현 세부사항이지만 프로그래머가 관찰하는 결과는 같다. 이 보장 덕분에 객체의 일부인 배열 원소는 항상 안전하게 읽을 수 있고, 지역 변수와 달리 명시적 초기화가 필수가 아니다.

</details>

**Q3.** `for (int i = 0; i <= a.length; i++)`는 왜 컴파일은 되는데 실행에서 실패하는가? 컴파일러가 이 오류를 잡지 못하는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

문법과 타입은 올바르므로 컴파일은 통과한다. 인덱스가 범위 안인지는 실행 중에 정해지는 값(`i`, 배열의 실제 길이)에 달려 있고, 일반적으로 컴파일러가 모든 경우를 증명할 수 없다. 대신 JVM이 배열 접근마다 `0 <= i < length`를 검사하여 `i == a.length`일 때 `ArrayIndexOutOfBoundsException`을 던진다. 이 검사는 메모리 안전성을 위한 명세상의 동작이다. 원인은 조건이 `i == length`일 때도 본문에 진입시킨 것이고, `<`로 바꾸면 해결된다.

</details>

**Q4.** 향상된 `for`로 `int[]`의 모든 원소를 2배로 만들려는 코드가 아무 효과가 없는 이유를 설명하라. 어떻게 고치는가?

<details><summary>모범 설명 보기</summary>

반복 변수는 매 반복마다 원소 값을 복사해 담은 지역 변수이다. 그 변수를 바꿔도 배열 객체의 원소는 바뀌지 않는다. 배열 원소를 바꾸려면 배열 참조와 인덱스로 `a[i] = a[i] * 2`처럼 접근하는 인덱스 `for`를 써야 한다.

</details>

**Q5.** 배열 변수가 담고 있는 것은 무엇인가? `new String[2]`를 만들었을 때 원소와 변수 각각에는 무엇이 들어 있는가?

<details><summary>모범 설명 보기</summary>

배열 변수에는 힙에 있는 배열 객체를 가리키는 참조가 들어 있다. `new String[2]`로 만든 배열 객체에는 길이 2의 원소 칸이 있고 각 칸은 `String` 참조를 담는데, 아직 아무것도 대입하지 않았으므로 둘 다 `null`이다. 문자열 객체는 아직 하나도 만들어지지 않았다. 변수는 배열 객체를, 배열 원소는 (나중에) 문자열 객체를 가리키는 두 단계 참조 구조이다.

</details>

## 관련 실습

이 강의의 개념을 코드로 확인하는 정규 실습은 다음과 같다.

- [J04-E02 성적 배열 통계 메서드 구현](exercise:J04-E02): 배열을 순회해 최댓값, 평균, 조건을 만족하는 원소 수를 구한다. 빈 배열 입력을 명세대로 처리하는 것이 핵심 경계이다.

풀이 전에 위 오류 예제의 점검 순서를 떠올리고, 빈 배열과 길이 1인 배열에서 코드가 무엇을 하는지 먼저 손으로 추적해 본다. 이 강의 다음에는 [참조와 메모리 구조: 별칭과 복사](lesson:J04-L02)로 이어진다.

## 참고 자료

- [The Java Language Specification, Java SE 17, Chapter 10. Arrays](https://docs.oracle.com/javase/specs/jls/se17/html/jls-10.html): 배열 타입, 생성, 초기화, 접근의 규칙 원문.
- [The Java Language Specification, Java SE 17, Chapter 4. Types, Values, and Variables](https://docs.oracle.com/javase/specs/jls/se17/html/jls-4.html): 4.12.5절에 변수의 초기값 규칙이 있다.
- [The Java Language Specification, Java SE 17, Chapter 15. Expressions](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html): 배열 생성 식과 배열 접근 식의 평가 규칙.
- [The Java Tutorials: Arrays](https://docs.oracle.com/javase/tutorial/java/nutsandbolts/arrays.html): 선언, 생성, 접근을 다루는 공식 튜토리얼.
- [Java SE 17 API: ArrayIndexOutOfBoundsException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/ArrayIndexOutOfBoundsException.html)
