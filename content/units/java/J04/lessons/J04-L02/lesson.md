---
id: J04-L02
unit: J04
title: "참조와 메모리 구조: 별칭과 복사"
order: 2
summary: 스택 프레임의 참조 변수와 힙의 배열 객체, 대입과 메서드 인자 전달에서 생기는 별칭, null 참조, 얕은 복사와 깊은 복사, Arrays.copyOf와 clone의 동작을 메모리 관점에서 설명한다.
objectives:
  - 스택의 참조 변수와 힙의 배열 객체를 그림으로 그리고 대입 후의 별칭 관계를 예측한다
  - Java가 항상 값에 의한 전달이며 참조 타입에서는 참조 값이 복사된다는 점을 근거로 메서드 호출 후의 배열 상태를 예측한다
  - null 참조와 NullPointerException의 발생 조건을 설명한다
  - 얕은 복사와 깊은 복사를 구분하고 Arrays.copyOf, clone, 수동 복사를 상황에 맞게 선택한다
prerequisites: [J04-L01]
estimated_minutes: 50
related_exercises: [J04-E01, J04-E03]
examples: [J04-L02-X01, J04-L02-X02, J04-L02-X03, J04-L02-X04]
references:
  - {title: "The Java Language Specification, Java SE 17, Chapter 10. Arrays", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-10.html"}
  - {title: "The Java Language Specification, Java SE 17, Chapter 4. Types, Values, and Variables", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-4.html"}
  - {title: "The Java Tutorials: Passing Information to a Method or a Constructor", url: "https://docs.oracle.com/javase/tutorial/java/javaOO/arguments.html"}
  - {title: "Java SE 17 API: java.util.Arrays", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Arrays.html"}
  - {title: "Java SE 17 API: NullPointerException", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/NullPointerException.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 스택의 참조 변수와 힙의 배열 객체를 그림으로 그리고, 대입문 하나가 그림을 어떻게 바꾸는지 예측한다.
- "Java는 항상 값에 의한 전달"이라는 말의 정확한 뜻을 설명하고, 메서드가 배열 원소를 바꾸는 경우와 매개변수에 새 배열을 대입하는 경우를 구분해 결과를 예측한다.
- `null` 참조가 무엇이고 `NullPointerException`이 어떤 연산에서 발생하는지 설명한다.
- 얕은 복사와 깊은 복사를 구분하고, `Arrays.copyOf`, `clone`, 수동 복사를 상황에 맞게 고른다.

## 선수 지식

- [배열의 선언, 생성, 순회](lesson:J04-L01): 배열 변수는 배열 객체를 가리키는 참조를 담고, 배열 객체는 힙에 만들어진다는 사실. 원소 기본값과 인덱스 범위 검사.
- J02에서 다룬 지역 변수와 스택 프레임, 기본형 값의 복사.
- 이 강의는 인자 전달을 보이기 위해 `main` 밖에 `static void setFirst(int[] p) { ... }` 같은 메서드를 정의해 호출한다. 메서드의 선언과 호출 규칙은 J05 단원에서 정식으로 다루므로, 여기서는 "괄호 안의 매개변수 `p`는 호출할 때 인자 값을 받는 그 메서드의 지역 변수"라는 점만 알고 주어진 형태를 그대로 사용한다.
- 이 강의의 일부 예제는 `int[][]`(배열의 배열)를 얕은 복사의 사례로 쓴다. 구조와 문법은 [다음 강의](lesson:J04-L03)에서 다루므로, 여기서는 "원소가 다시 배열 참조인 배열"로 주어진 형태를 그대로 사용한다.

## 개념과 배경

### 정의

Java의 타입은 기본형(primitive)과 참조형(reference)으로 나뉜다. 기본형 변수는 값 자체를 담고, 참조형 변수는 객체를 가리키는 참조(reference)를 담는다. 배열은 객체이므로 `int[]` 변수는 참조형이다. 이 강의에서 쓰는 용어는 다음과 같다.

- **참조 값**: 힙의 특정 객체를 식별하는 값. 변수에 저장되고 복사될 수 있다. 숫자 주소로 구현될 수도 있지만 명세는 그 표현을 정하지 않는다.
- **별칭(alias)**: 같은 객체를 가리키는 둘 이상의 참조. 한쪽으로 객체를 바꾸면 다른 쪽에서도 바뀐 것이 보인다.
- **`null`**: 어떤 객체도 가리키지 않는 특수한 참조 값.
- **얕은 복사(shallow copy)**: 객체의 필드(배열이면 원소)를 하나씩 복사하되, 그것이 참조라면 참조 값만 복사하는 것. 원소가 가리키는 객체는 원본과 복사본이 공유한다.
- **깊은 복사(deep copy)**: 원소가 가리키는 객체까지 재귀적으로 새로 복사해 원본과 완전히 독립된 구조를 만드는 것.

### 존재 이유

기본형만 있으면 값이 변수 사이에서 항상 복사되므로 이해하기 쉽지만, 큰 데이터를 메서드에 넘길 때마다 전체가 복사되어야 한다. 객체를 힙에 두고 참조만 전달하면 100만 개짜리 배열도 참조 하나(64비트 HotSpot에서 보통 4바이트 또는 8바이트이며, 크기는 구현 세부사항이다)를 복사하는 비용으로 메서드에 전달된다. 대신 대가가 있다. 같은 객체를 여러 참조가 가리킬 수 있어서 어느 코드가 객체를 바꾸는지 추적해야 한다. 배열 관련 결함의 상당수, 즉 입력 배열이 의도치 않게 변경되었거나 두 변수가 같은 배열을 공유해 서로의 값을 덮어쓰는 문제는 이 구조에서 나온다. "복사해야 하는가, 공유해도 되는가"를 판단하는 힘이 이 강의의 목적이다.

## 문법과 사용법

### 대입과 비교

```java
int[] a = {1, 2, 3};
int[] b = a;            // 참조 값을 복사한다. 배열은 하나뿐이다.
b[0] = 9;               // a[0]도 9로 보인다.

boolean same = (a == b);                  // 참조 비교: 같은 객체이면 true
boolean sameContent = Arrays.equals(a, b); // 내용 비교: 길이와 모든 원소가 같으면 true
```

참조형에서 `==`는 "두 참조가 같은 객체를 가리키는가"를 검사한다. 내용이 같아도 객체가 다르면 `false`이다. 내용을 비교하려면 `Arrays.equals`를 쓴다(계약은 [L03](lesson:J04-L03)에서 정리한다).

### 메서드 인자 전달

```java
static void setFirst(int[] p) {
    p[0] = 100;                    // 호출자의 배열이 바뀐다
}

static void replace(int[] p) {
    p = new int[] {-1, -1, -1};    // 호출자의 변수는 바뀌지 않는다
}
```

두 메서드의 차이가 이 강의의 핵심이다. 아래 "동작 원리"에서 이유를 설명한다.

### 복사 방법

```java
int[] c1 = Arrays.copyOf(src, src.length);        // 같은 길이로 복사
int[] c2 = Arrays.copyOf(src, 5);                 // 길이 5: 모자라면 기본값으로 채우고, 짧으면 자른다
int[] c3 = Arrays.copyOfRange(src, 1, 3);         // [1, 3) 구간만 복사
int[] c4 = src.clone();                           // 배열의 clone은 같은 타입의 새 배열을 돌려준다
int[] c5 = new int[src.length];                   // 수동 복사
for (int i = 0; i < src.length; i++) {
    c5[i] = src[i];
}
System.arraycopy(src, 0, c5, 0, src.length);      // 기존 배열 사이의 복사
```

`System.arraycopy`를 뺀 나머지는 모두 "새 배열 객체를 만들어 원소를 옮긴다"는 같은 일을 한다. `clone()`은 모든 배열 타입이 공개 메서드로 제공하고(JLS 10.7), `int[]`에서는 캐스트 없이 `int[]`를 돌려받는다. `Arrays.copyOf`는 길이를 바꾸어 복사할 수 있고, 새 길이가 원본보다 길면 남는 원소를 기본값으로 채운다. 새 길이가 음수이면 `NegativeArraySizeException`이다. `System.arraycopy`는 이미 만들어진 두 배열 사이에서 구간을 복사한다.

## 동작 원리

### 대입은 참조 값의 복사

`int[] b = a;`를 실행해도 힙의 배열은 늘어나지 않는다. 지역 변수 `a`에 들어 있던 참조 값이 지역 변수 `b`에 복사될 뿐이다. 바이트코드로는 `aload_1`(a의 참조를 스택에 올림)과 `astore_2`(그 값을 b에 저장)에 해당하며 배열을 만드는 `newarray`는 등장하지 않는다.

```mermaid
flowchart LR
  subgraph Stack["스택: main 프레임"]
    A["a (참조)"]
    B["b (참조)"]
  end
  subgraph Heap["힙"]
    subgraph Obj1["int 배열 객체 #1, length = 3"]
      E0["[0] = 9"]
      E1["[1] = 2"]
      E2["[2] = 3"]
    end
  end
  A --> Obj1
  B --> Obj1
```

`a`와 `b`가 같은 객체를 가리키므로 `b[0] = 9`는 객체 #1의 원소를 바꾸고, `a[0]`을 읽으면 9가 나온다. 이후 `b = new int[] {7, 7};`을 실행하면 새 객체 #2가 만들어지고 `b`만 #2를 가리킨다. `a`는 그대로 객체 #1을 가리킨다. **변수에 대입하는 일**과 **객체 안을 바꾸는 일**은 서로 다른 연산이다. 앞의 것은 화살표를 옮기고 뒤의 것은 화살표가 가리키는 객체 내부를 바꾼다.

### 값에 의한 전달

Java의 메서드 인자 전달 방식은 하나뿐이고, 항상 값에 의한 전달(pass by value)이다. 호출 시 인자 식의 값을 평가해서 매개변수라는 새 지역 변수에 복사한다. 기본형 인자에서는 그 값이 숫자이고, 참조형 인자에서는 그 값이 **참조 값**이다. 그래서 "객체가 참조로 전달된다"는 표현은 부정확하다. 정확히는 "참조 값이 값으로 전달된다"이다. 이 둘의 차이는 다음 실험에서 드러난다.

호출 시점의 메모리를 보자. `replace(arr)`를 호출하면 `replace`의 새 스택 프레임이 만들어지고, 그 프레임의 지역 변수 `p`에 `arr`의 참조 값이 복사된다.

```mermaid
flowchart LR
  subgraph Stack["스택"]
    subgraph M["main 프레임"]
      ARR["arr (참조)"]
    end
    subgraph R["replace 프레임"]
      P["p (참조)"]
    end
  end
  subgraph Heap["힙"]
    O1["int 배열 #1: 100, 2, 3"]
    O2["int 배열 #2: 55, -1, -1"]
  end
  ARR --> O1
  P --> O2
```

그림은 `p = new int[] {-1, -1, -1};`과 `p[0] = 55;`가 끝난 시점이다. 호출 직후에는 `p`도 #1을 가리켰지만, 새 배열을 대입하는 순간 `p`의 화살표가 #2로 옮겨졌다. 이것은 `replace`의 프레임 안에 있는 변수 `p`만의 일이다. `main`의 `arr`은 복사본이 아닌 원본 변수이고 여전히 #1을 가리킨다. 메서드가 끝나 `replace` 프레임이 사라지면 #2는 아무도 가리키지 않아 가비지 컬렉션 대상이 된다.

반면 `setFirst`에서는 `p`가 `arr`과 같은 #1을 가리키는 채로 `p[0] = 100`을 실행한다. 화살표는 그대로이고 객체 #1 내부가 바뀌므로 호출이 끝난 뒤 `main`에서 바뀐 내용이 보인다. 요약하면 다음과 같다.

| 메서드 안의 동작 | 호출자에게 보이는가 |
|---|---|
| 매개변수가 가리키는 객체의 내용을 바꾼다 (`p[0] = ...`) | 보인다 (같은 객체) |
| 매개변수에 새 객체를 대입한다 (`p = new ...`) | 보이지 않는다 (복사된 변수만 바뀜) |
| 기본형 매개변수를 바꾼다 (`n = n + 1`) | 보이지 않는다 (값이 복사됨) |

이 모형은 JLS가 메서드 호출을 정의하는 방식과 일치한다(인자 식의 값이 새로 만들어진 매개변수 변수에 대입된다). 호출자의 변수를 메서드가 직접 바꾸는 방법은 없다. 호출자가 바뀐 결과를 받으려면 반환값을 쓴다(`arr = replace(arr);`).

### null 참조

`null`은 어떤 객체도 가리키지 않는 참조 값이다. 참조형 변수에 대입할 수 있고, 참조 타입 필드와 배열 원소의 기본값이기도 하다. `null`을 가진 변수에 객체가 필요한 연산(원소 접근 `scores[0]`, `scores.length`, 메서드 호출 `x.foo()`)을 하면 `NullPointerException`이 발생한다. 따라갈 객체가 없기 때문이다. 반대로 `scores == null` 비교, `scores = null` 대입은 객체가 필요 없으므로 안전하다.

`NullPointerException` 메시지는 최근 JDK에서 어떤 식이 `null`이었는지를 설명한다(예: `Cannot read the array length because "<local1>" is null`). 컴파일 시 `-g` 옵션으로 변수 이름 정보를 남기지 않으면 지역 변수는 `<local1>`처럼 번호로 표시된다. 이 메시지의 정확한 형태는 JDK 구현에 속한다. 변수 이름이 나오지 않아도 스택 트레이스의 줄 번호로 어느 식인지 좁힐 수 있다.

### 얕은 복사와 깊은 복사

`clone`과 `Arrays.copyOf`는 새 배열을 만들어, `System.arraycopy`는 이미 있는 대상 배열에 원소를 **한 칸씩 대입**한다. 원소가 기본형이면 값이 복사되어 원본과 복사본이 완전히 독립이다. 원소가 참조이면 참조 값이 복사되어 두 배열의 같은 위치 원소가 같은 객체를 가리킨다. 이것이 얕은 복사이다.

```mermaid
flowchart LR
  subgraph Stack["스택"]
    BOARD["board (참조)"]
    SH["shallow (참조)"]
  end
  subgraph Heap["힙"]
    OUT1["바깥 배열 #1 (원소 2칸)"]
    OUT2["바깥 배열 #2 (clone)"]
    R0["행 배열: 77, 2"]
    R1["행 배열: 3, 4"]
  end
  BOARD --> OUT1
  SH --> OUT2
  OUT1 --> R0
  OUT1 --> R1
  OUT2 --> R0
  OUT2 --> R1
```

바깥 배열은 두 개이지만 행 배열은 둘뿐이고 양쪽이 공유한다. 그래서 `shallow[0][0] = 77`은 `board[0][0]`에서도 보인다. 깊은 복사는 안쪽 배열도 하나씩 새로 만들어야 하므로 직접 반복문으로 작성한다. 어느 수준까지 복사해야 독립되는지는 데이터 구조에 달려 있고, `clone` 한 번으로 해결된다고 가정하면 안 된다.

## 실행 예제

{{example:J04-L02-X01}}

`b = a` 후 `b[0] = 9`를 했는데 `a`를 출력하면 `[9, 2, 3]`이다. 배열이 하나뿐이기 때문이다. `a == b`가 `true`인 것도 같은 이유이다. `c`는 내용은 같지만 다른 객체이므로 `a == c`는 `false`이고, 내용 비교인 `Arrays.equals`만 `true`이다. 마지막 두 줄에서 `b = new int[] {7, 7}`은 `b`의 화살표만 옮기므로 `a`는 `[9, 2, 3]` 그대로이다.

{{example:J04-L02-X02}}

`setFirst` 호출 뒤 `arr`이 `[100, 2, 3]`으로 바뀐 것은 매개변수가 같은 객체를 가리켰기 때문이다. 이어서 `replace`를 호출했지만 출력이 `[100, 2, 3]`으로 똑같다. `replace` 안의 `p = new int[] {...}`는 복사된 지역 변수 `p`만 바꾸었고, 그 뒤의 `p[0] = 55`도 새 객체에만 쓰였다. 마지막 `bump`는 기본형 `int`도 같은 방식임을 보여 준다. `x`는 5로 남는다. 세 경우 모두 "매개변수는 호출자 변수의 복사본"이라는 한 규칙으로 설명된다.

{{example:J04-L02-X03}}

첫 두 줄에서 `src[0] = 99`로 원본을 바꿨지만 `copyOf`와 `clone` 결과는 `[1, 2, 3, 0, 0]`, `[1, 2, 3]`으로 영향을 받지 않았다. `copyOf(src, 5)`는 길이를 5로 늘리면서 뒤의 두 칸을 기본값 0으로 채웠다. 원소가 기본형이므로 복사본은 독립이다. 반면 `board.clone()`으로 만든 `shallow`는 행 배열을 공유하므로 `shallow[0][0] = 77`이 `board[0][0]`을 77로 만들었다. 직접 만든 `deep`은 행마다 `clone()`을 호출해 독립시켰기 때문에 `deep[1][1] = -4`가 `board[1][1]`에 영향을 주지 않는다(4 유지).

## 오류 예제

{{example:J04-L02-X04}}

`준비`가 출력된 뒤, `scores.length`를 읽는 줄에서 다음 예외가 발생한다.

```
Exception in thread "main" java.lang.NullPointerException: Cannot read the array length because "<local1>" is null
	at Main.main(Main.java:5)
```

`scores`는 `null`을 담고 있어서 따라갈 배열 객체가 없다. 메시지가 `"<local1>"`인 것은 지역 변수 이름이 클래스 파일에 없어서 번호로 표시되었기 때문이다. 이 이름과 문구는 JDK 구현에 따라 다를 수 있다. 이 오류는 컴파일 시점에는 잡히지 않는다. `null`을 대입한 변수가 실제로 `null`인지는 일반적으로 실행해 봐야 알 수 있기 때문이다.

수정 방향은 원인에 따라 다르다. 배열이 있어야 하는 곳이라면 `new int[...]`로 만든다. 입력으로 `null`이 올 수 있고 이를 허용한다면 사용 전에 `if (scores == null)`로 확인하고 처리 방침(빈 배열로 간주, 예외 던지기 등)을 명세에 정한다. `null`을 습관적으로 방어하기보다 "어디서 `null`이 생겨서 여기까지 왔는가"를 거슬러 올라가 근본 원인을 고치는 편이 낫다.

## 흔한 오해와 실패 원인

**오해 1. "`b = a`는 배열을 복사한다."**
복사되는 것은 참조 값이다. 배열 객체는 하나이다. 배열을 복사하려면 `clone`, `Arrays.copyOf` 등으로 새 객체를 만들어야 한다. 입력 배열을 정렬하거나 뒤집는 메서드가 호출자의 데이터를 망가뜨리는 결함은 대부분 이 오해에서 나온다.

**오해 2. "Java는 객체를 참조로 전달(call by reference)한다."**
Java에는 호출자 변수 자체를 가리키는 진짜 참조 전달이 없다. 객체의 참조 값이 값으로 복사된다. 그래서 메서드 안에서 객체 내용을 바꾸는 것은 호출자에게 보이지만, 매개변수에 새 객체를 대입하는 것은 보이지 않는다. 두 번째 사실을 설명하지 못하면 "참조 전달"이라는 말은 틀린 것이다.

**오해 3. "`final int[] a`이면 원소도 못 바꾼다."**
`final`은 변수가 다른 객체를 가리키는 것을 막을 뿐이다. `a[0] = 5`는 허용된다. 배열 내용을 불변으로 만드는 언어 기능은 없다.

**오해 4. "`clone`이나 `copyOf`를 쓰면 항상 독립된 복사본이 생긴다."**
원소가 기본형일 때만 그렇다. 원소가 참조이면 같은 객체를 공유하는 얕은 복사이다. 2차원 배열, 객체 배열에서 특히 주의한다.

**오해 5. "`==`는 내용이 같은지 비교한다."**
배열에서 `==`는 같은 객체인지를 비교한다. 내용 비교는 `Arrays.equals`(2차원 이상은 `Arrays.deepEquals`)이다.

**오해 6. "`System.out.println(arr)`으로 내용을 볼 수 있다."**
배열은 `toString`을 내용 기준으로 정의하지 않아 `[I@`로 시작하는 타입 코드와 해시코드가 붙은 문자열이 출력된다. 이 값은 실행마다 달라질 수 있어서 예제의 기대 출력으로 쓸 수 없다. 내용은 `Arrays.toString(arr)`로 출력한다.

**실패 원인 점검 순서.** 배열 값이 "예상치 못하게 바뀌었다"면 먼저 그 배열에 대한 참조가 어디에 몇 개 있는지 그린다. 스택에 변수 이름을, 힙에 객체를 그리고 모든 대입문과 메서드 호출마다 화살표를 갱신하면 대부분 원인이 드러난다. "바뀌어야 하는데 안 바뀌었다"면 매개변수에 새 배열을 대입하고 있지 않은지, 복사본을 고치고 있지 않은지 본다.

## 실무 적용과 한계

실무에서 이 지식이 가장 자주 쓰이는 곳은 방어적 복사(defensive copy)이다. 클래스가 배열을 받아 보관하거나 돌려줄 때, 호출자가 같은 배열을 나중에 바꿔서 내부 상태를 깨뜨리는 일을 막기 위해 생성자에서 받은 배열을 `clone()`/`Arrays.copyOf`로 복사해 저장하고, getter에서도 복사본을 돌려주는 패턴이다. 객체 지향 단원에서 다시 다루지만 원리는 이 강의의 별칭과 같다.

메서드 설계에서는 "입력 배열을 바꾸는가"를 명세에 적는 습관이 필요하다. 정렬처럼 제자리(in-place)로 바꾸는 메서드는 그 사실이 이름이나 문서에 드러나야 하고, 원본을 보존해야 하면 복사본을 만들어 작업한다. 복사에는 시간과 메모리 비용이 들므로 호출 빈도와 배열 크기를 보고 선택한다. 대용량 배열을 반복해서 복사하면 성능이 저하되고, 반대로 공유를 방치하면 결함이 생기므로 트레이드오프이다.

한계로는 다음이 있다. 얕은 복사만 제공하는 `clone`과 `copyOf`로는 중첩 구조의 독립성을 보장할 수 없고, 깊은 복사는 직접 작성해야 한다. `null`은 컴파일러가 대부분 추적하지 못하므로 실행 중에야 `NullPointerException`으로 드러난다. 이를 줄이기 위해 "배열을 반환하는 메서드는 `null` 대신 빈 배열을 돌려준다"처럼 팀 규칙을 정하기도 한다. 이 강의의 메모리 그림은 개념 모형이고, 객체 배치와 참조 표현은 JVM 구현이 정한다. 프로그램이 의존해도 되는 것은 별칭과 값 전달의 의미 규칙뿐이다.

## 자기 설명 확인 문제

**Q1.** `int[] b = a;` 이후 `b[0] = 9;`를 실행하면 `a[0]`은 왜 바뀌는가? 그림으로 설명해 보라.

<details><summary>모범 설명 보기</summary>

`int[] b = a;`는 `a`에 들어 있는 참조 값을 `b`에 복사할 뿐 배열 객체를 새로 만들지 않는다. 스택의 `a`와 `b`가 힙의 같은 배열 객체를 가리키는 별칭 상태가 된다. `b[0] = 9`는 `b`가 가리키는 객체의 0번 원소를 바꾸는 연산이고, `a`도 같은 객체를 가리키므로 `a[0]`을 읽으면 9가 나온다.

</details>

**Q2.** 메서드 안에서 `p[0] = 100`은 호출자의 배열을 바꾸는데, `p = new int[]{...}`는 왜 바꾸지 못하는가? "참조로 전달된다"는 표현은 왜 부정확한가?

<details><summary>모범 설명 보기</summary>

호출 시 `arr`의 참조 값이 새 지역 변수 `p`에 복사되어 `p`와 `arr`이 같은 객체를 가리킨다. `p[0] = 100`은 그 객체의 내용을 바꾸므로 호출자에게 보인다. `p = new int[]{...}`는 변수 `p` 자신의 값(참조)을 바꾸는 것이어서 복사본인 `p`만 새 객체를 가리키게 되고, 호출자의 `arr`은 그대로이다. 진짜 참조 전달이라면 `p`가 `arr` 변수 자체의 별칭이어서 `p`의 재대입이 `arr`에도 반영되어야 하지만 Java에서는 그렇지 않다. 따라서 "참조 값이 값으로 전달된다"가 정확한 표현이다.

</details>

**Q3.** `int[] copy = original.clone();`으로 만든 복사본에서 원소를 바꿔도 원본이 안전한 이유는 무엇인가? 같은 방법이 `int[][]`에서는 왜 충분하지 않은가?

<details><summary>모범 설명 보기</summary>

`clone`은 새 배열 객체를 만들고 원소를 한 칸씩 복사한다. `int` 원소는 값이 복사되므로 복사본의 원소를 바꿔도 원본에 영향이 없다. `int[][]`의 원소는 안쪽 배열을 가리키는 참조이므로 참조 값만 복사되어 바깥 배열 둘이 같은 안쪽 배열들을 공유한다. 안쪽 배열의 원소를 바꾸면 원본에서도 보이게 되어 독립된 복사가 되지 못한다. 안쪽 배열까지 각각 복사하는 깊은 복사를 직접 구현해야 한다.

</details>

**Q4.** `null`이 담긴 배열 변수에 `.length`를 읽으면 왜 컴파일은 되는데 실행에서 실패하는가? `scores == null`은 왜 안전한가?

<details><summary>모범 설명 보기</summary>

`.length`는 문법과 타입 면에서 올바르므로 컴파일된다. 변수가 실제로 `null`인지는 보통 실행 중에야 알 수 있다. 실행 시 `.length`는 참조를 따라 배열 객체의 필드를 읽는 연산인데 따라갈 객체가 없어서 `NullPointerException`이 발생한다. `scores == null`은 참조 값 자체를 비교하는 것으로 객체에 접근하지 않으므로 `null`이어도 예외 없이 `true`가 된다.

</details>

**Q5.** `final int[] a = {1, 2};`일 때 `a[0] = 5;`는 허용되고 `a = new int[2];`는 컴파일 오류인 이유는?

<details><summary>모범 설명 보기</summary>

`final`은 변수 `a`에 다른 값(다른 객체를 가리키는 참조)을 다시 대입하는 것을 막는다. `a = new int[2]`는 변수 재대입이므로 오류이다. `a[0] = 5`는 변수 `a`의 값은 그대로 두고 `a`가 가리키는 객체 안의 원소를 바꾸는 것이므로 `final`과 무관하게 허용된다. 변수의 불변성과 객체의 불변성은 다른 개념이다.

</details>

## 관련 실습

- [J04-E01 배열 참조와 별칭의 실행 결과 예측](exercise:J04-E01): 대입과 인자 전달에서 별칭이 생기는 과정을 추적해 출력을 예측한다. 이 강의의 그림 그리기 연습으로 풀기에 적합하다.
- [J04-E03 배열 뒤집기와 회전의 결함 수정](exercise:J04-E03): 인덱스 경계 오류와 원본 배열을 의도치 않게 바꾸는 별칭 결함을 테스트 실패에서 추적해 고친다.

권장 순서는 E01로 예측 연습을 한 뒤 E03으로 실제 결함을 고치는 것이다. E03에서 테스트가 실패하면 "이 메서드가 입력 배열을 바꾸고 있는가"를 먼저 그림으로 확인한다. 이후 [다차원 배열과 Arrays 유틸리티](lesson:J04-L03)로 이어진다.

## 참고 자료

- [The Java Language Specification, Java SE 17, Chapter 10. Arrays](https://docs.oracle.com/javase/specs/jls/se17/html/jls-10.html): 배열 객체와 10.7절의 `clone` 규정.
- [The Java Language Specification, Java SE 17, Chapter 4. Types, Values, and Variables](https://docs.oracle.com/javase/specs/jls/se17/html/jls-4.html): 기본형과 참조형, 참조 값과 `null`.
- [The Java Tutorials: Passing Information to a Method or a Constructor](https://docs.oracle.com/javase/tutorial/java/javaOO/arguments.html): 참조 타입 인자의 전달 방식 설명.
- [Java SE 17 API: java.util.Arrays](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Arrays.html): `copyOf`, `copyOfRange`, `equals`의 계약.
- [Java SE 17 API: NullPointerException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/NullPointerException.html)
