---
id: J03-L04
unit: J03
title: 제어 흐름의 내부 동작과 반복 비용
order: 4
summary: if와 반복문이 바이트코드의 조건 점프와 goto로 바뀌는 방식, switch의 tableswitch와 lookupswitch, 반복 횟수와 수행 시간의 관계(n회와 제곱근 회의 비교), 입력이 끝날 때까지 읽는 패턴을 javap 출력과 카운터로 확인한다.
objectives:
  - if, for, while이 바이트코드에서 조건 점프와 goto로 표현되는 구조를 javap 출력에서 읽는다
  - 소스의 조건과 점프 명령의 조건이 반대로 보이는 이유를 설명한다
  - switch가 tableswitch 또는 lookupswitch로 컴파일되는 차이를 설명하고 선택이 컴파일러 구현에 속함을 구분한다
  - 약수가 쌍을 이루는 성질을 근거로 제곱근까지만 나누는 소수 판별을 설계하고 long 사용 이유를 설명한다
  - 입력이 끝날 때까지 읽는 반복과 개수가 먼저 주어지는 반복의 차이를 구분해 구현한다
prerequisites: [J03-L01, J03-L03]
estimated_minutes: 55
related_exercises: [J03-E07, J03-E03]
examples: [J03-L04-X01, J03-L04-X02, J03-L04-X03, J03-L04-X04, J03-L04-X05, J03-L04-X06]
references:
  - {title: "The Java Virtual Machine Specification, Java SE 17, Chapter 3. Compiling for the Java Virtual Machine", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-3.html"}
  - {title: "The Java Virtual Machine Specification, Java SE 17, Chapter 6. The Java Virtual Machine Instruction Set", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-6.html"}
  - {title: "The Java Language Specification, Java SE 17, Chapter 14. Blocks, Statements, and Patterns", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-14.html"}
  - {title: "Java SE 17 API: java.util.Scanner", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Scanner.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `javap -c` 출력에서 조건 점프(`if_icmpge` 등)와 `goto`를 찾아 `if`, `for`, `while`의 구조를 되짚는다.
- 소스의 조건 `i < 3`이 점프 명령 `if_icmpge`로 나타나는 이유, 즉 "조건이 거짓일 때 건너뛴다"는 구조를 설명한다.
- `switch`의 `tableswitch`와 `lookupswitch`가 어떻게 다르고, 어느 쪽이 선택되는지가 왜 컴파일러 구현 문제인지 말한다.
- 약수가 쌍을 이룬다는 사실로 제곱근까지만 나누면 충분함을 논증하고, 이때 `long`이나 `i <= n / i`를 쓰는 이유를 설명한다.
- 입력이 끝날 때까지 읽는 반복과 개수가 먼저 주어지는 반복을 구현하고 각각이 실패하는 경우를 구분한다.

## 선수 지식

- [조건문과 switch 식](lesson:J03-L01): `if-else` 사슬, `switch` 문의 `case`와 `break`.
- [break, continue, 중첩 반복](lesson:J03-L03): `break`와 `continue`가 도착하는 곳. 이 강의는 그 도착 지점이 바이트코드에서는 `goto`의 목적지임을 보인다.
- [반복문과 반복 불변식](lesson:J03-L02): `for`, `while`의 실행 순서와 반복 횟수 세기.
- J01의 `javap -c` 읽기 기초(피연산자 스택, 지역 변수 슬롯, `iload`, `iadd`, `istore`)와 `Scanner`의 `nextInt`, J02의 정수 오버플로와 `long`.
- 이 강의의 모든 코드는 `main` 안에 쓴다. 소수 판별을 메서드로 분리하면 더 깔끔하지만 메서드 정의는 J05에서 다루므로 지금은 쓰지 않는다. 시간 복잡도의 엄밀한 정의(O 표기)는 보충 교재 S-MATH03(지수, 로그, 시간복잡도)과 J12 단원으로 미루고, 여기서는 "입력이 $n$일 때 본문이 몇 번 도는가"만 센다.

## 개념과 배경

### 두 가지 질문

이 강의는 같은 주제를 두 방향에서 본다.

1. **내부 동작**: 우리가 쓴 `if`, `for`, `while`, `switch`는 JVM에게 어떤 명령열로 전달되는가?
2. **비용**: 반복문의 본문이 몇 번 도는가가 프로그램이 끝나는 데 걸리는 시간을 어떻게 좌우하는가?

두 질문은 이어져 있다. 바이트코드를 보면 반복문이 결국 "조건 검사, 본문, 갱신, 되돌아가기"라는 명령 몇 개의 되풀이임이 드러난다. 따라서 비용은 되풀이 횟수에 비례한다는 직관이 생기고, 같은 답을 구하는 알고리즘이라도 되풀이 횟수를 줄이는 쪽이 이긴다는 판단으로 이어진다.

### 바이트코드에는 `if`도 `for`도 없다

JVM의 명령 집합(JVMS 6장)에는 `if`, `for`, `while`에 해당하는 구조적 명령이 없다. 있는 것은 **조건 점프**(조건이 참이면 지정한 오프셋으로 이동)와 **무조건 점프**(`goto`)이다. 컴파일러 javac가 소스의 구조를 이 점프들로 풀어 쓴다. 이 변환 방식은 JVMS 3장이 예시로 보여 주지만 명세가 "반드시 이렇게 컴파일해야 한다"고 정한 것은 아니다. 이 강의에서 보는 구체적인 명령 선택과 오프셋은 JDK 17의 javac가 낸 결과이고, 컴파일러 버전이나 구현에 따라 달라질 수 있다. 의미(실행 결과)가 같으면 다른 명령열도 올바른 컴파일이다.

### 비용을 횟수로 센다

시간(밀리초)은 컴퓨터, 실행 환경, 다른 프로그램에 따라 달라지므로 교재의 기준이 되지 못한다. 대신 "본문이 몇 번 도는가"를 센다. 이 값은 입력만 정해지면 결정되고, 환경과 무관하며, 실행 시간과 대체로 같은 방향으로 움직인다. 이 방식으로 $n$회 반복과 $\sqrt{n}$회 반복을 비교하는 것이 이 강의의 중심이다.

## 문법과 사용법

### javap로 컴파일 결과 보기

학습 환경이 아니라 개인 PC에서 확인할 때는 다음 순서로 한다. 소스를 컴파일한 뒤 `-c` 옵션으로 명령을 출력한다.

```text
javac Main.java
javap -c Main
```

J01에서 읽은 것처럼 각 줄은 `오프셋: 명령 피연산자` 형식이다. 오프셋은 `main` 메서드 코드 안의 바이트 위치이고, 점프 명령의 피연산자는 이동할 목적지의 오프셋이다. 이 강의의 출력은 모두 호스트의 JDK 17에서 만든 것이며 `main`의 본문만 발췌했다. `args`는 지역 변수 슬롯 0이다.

### 입력이 끝날 때까지 읽는 형태

```java
Scanner sc = new Scanner(System.in);
while (sc.hasNextInt()) {
    int v = sc.nextInt();
    // v 처리
}
```

`hasNextInt()`는 다음 토큰이 정수이면 `true`, 읽을 토큰이 없거나 정수가 아니면 `false`를 돌려준다. `hasNext()`는 토큰이 하나라도 남았는지만 본다. `Scanner`는 J01에서 배웠으며 이 두 메서드는 `nextInt()`처럼 `Scanner` 객체에 `.`을 붙여 호출하는 같은 형태이다. 메서드 호출 규칙은 뒤 단원에서 정식으로 다루므로 여기서는 주어진 형태를 그대로 사용한다.

### 개수가 먼저 주어지는 형태

```java
int n = sc.nextInt();
for (int i = 0; i < n; i++) {
    int v = sc.nextInt();
    // v 처리
}
```

이 형태는 입력 형식이 "첫 줄에 개수 $n$, 이어서 $n$개의 값"으로 약속되어 있을 때 쓴다. 약속이 어긋나 값이 모자라면 `nextInt()`가 예외를 던진다(아래 오류 예제).

## 동작 원리

### 반복문은 조건 점프와 goto로 풀린다

다음 소스를 JDK 17 javac로 컴파일하고 `javap -c`한 `main`의 앞부분이다.

```java
int sum = 0;
for (int i = 0; i < 3; i++) {
    sum += i;
}
System.out.println(sum);
```

```text
       0: iconst_0
       1: istore_1          // sum = 0
       2: iconst_0
       3: istore_2          // i = 0
       4: iload_2           // 스택에 i
       5: iconst_3          // 스택에 3
       6: if_icmpge     19  // i >= 3 이면 19번으로 (반복 종료)
       9: iload_1
      10: iload_2
      11: iadd
      12: istore_1          // sum += i
      13: iinc          2, 1 // i++
      16: goto          4   // 조건 검사로 되돌아간다
      19: getstatic     #7  // System.out
      22: iload_1
      23: invokevirtual #13 // println(int)
      26: return
```

읽는 순서는 이렇다. 0~3번에서 초기화한다. 4~6번이 조건 검사이고, 9~12번이 본문이며, 13번이 갱신, 16번의 `goto 4`가 맨 위로의 되돌아가기이다. 소스 조건은 `i < 3`인데 점프 명령은 `if_icmpge`(greater or equal)이다. 점프 명령은 "**반복을 끝내는 조건**일 때 건너뛴다"는 뜻으로 쓰였기 때문이다. 조건이 참이면 그대로 다음 줄(본문)로 떨어지고, 거짓이 되면 19번으로 건너뛴다. JDK 17 javac는 이렇게 조건 검사를 반복의 맨 위에 두고 소스의 조건을 반대로 뒤집은 점프를 쓴다. 이 배치는 javac의 선택이다. JVMS 3장의 `for` 예시는 먼저 `goto`로 반복의 맨 아래에 있는 조건 검사로 간 뒤, 소스와 같은 방향의 `if_icmplt`로 본문 위치로 되돌아가는 다른 배치를 보여 준다. 두 배치 모두 같은 의미이다.

같은 일을 `while`로 쓰면 어떻게 될까.

```java
int sum = 0;
int i = 0;
while (i < 3) {
    sum += i;
    i++;
}
System.out.println(sum);
```

JDK 17 javac의 `javap -c` 결과는 위 `for` 출력과 오프셋과 명령이 모두 같았다(두 소스에서 변수 선언 순서를 맞춘 경우이다). `for`와 `while`은 소스의 표현 방식일 뿐 바이트코드에서는 같은 "조건 검사, 본문, 갱신, goto" 구조라는 관찰이다. 어떻게 컴파일할지는 컴파일러가 정하므로, 이 동일성이 다른 컴파일러나 버전에서도 성립한다고 단정하지는 않는다.

```mermaid
flowchart TD
  INIT["초기화: i = 0"] --> COND["조건 검사: if_icmpge"]
  COND -->|"i >= 3 이면 점프"| EXIT["반복 다음 명령"]
  COND -->|"그렇지 않으면 다음 줄"| BODY["본문: sum += i"]
  BODY --> UPD["갱신: iinc i, 1"]
  UPD --> JMP["goto: 조건 검사 위치로"]
  JMP --> COND
```

### if와 불리언은 ifeq, ifne로 간다

`if (조건)`의 조건이 정수 비교이면 `if_icmpXX`, 한 값과 0의 비교이면 `ifXX`로 컴파일되는 경향이 있다. 불리언 변수는 0(거짓) 또는 1(참)로 다뤄지므로 `ifeq`(0이면 점프), `ifne`(0이 아니면 점프)가 쓰인다. 다음은 `main`의 앞부분이다. 첫 줄의 `args.length`는 프로그램을 실행할 때 넘긴 명령행 인자의 개수로, 컴파일러가 값을 미리 계산해 버리지 못하는 `int`를 얻으려고 썼다. `args`가 배열이라는 점과 `.length`의 뜻은 J04에서 다루므로 여기서는 주어진 형태를 그대로 사용한다.

```java
int n = args.length;   // 슬롯 1
int m = n * 2;         // 슬롯 2
boolean ok = n == 0;   // 슬롯 3
if (ok) {
    n = 10;
} else {
    n = 20;
}
// 이어서 아래 "break와 continue도 goto이다"의 for 반복과 System.out.println(n + m);이 온다.
```

0~6번(`n`과 `m`의 초기화)을 생략한 발췌이다.

```text
       7: iload_1           // n
       8: ifne           15  // n != 0 이면 15번으로 (ok에 0을 넣는 쪽)
      11: iconst_1
      12: goto          16
      15: iconst_0
      16: istore_3          // ok = (n == 0)
      17: iload_3           // ok
      18: ifeq          27    // ok가 0(거짓)이면 else 쪽으로
      21: bipush        10
      23: istore_1          // n = 10
      24: goto          30    // else를 건너뛴다
      27: bipush        20
      29: istore_1          // n = 20
```

7~16번은 `n == 0`이라는 비교 식을 0 또는 1이라는 값으로 만들어 `ok`에 저장하는 부분이다. 핵심은 두 가지이다. `if (ok)`가 `ifeq`로 시작해 **거짓이면 else로 건너뛰는** 구조이고, then 블록 끝에 `goto 30`이 있어 then을 실행한 뒤 else를 건너뛴다는 점이다. `else`가 없는 `if`에는 일반적으로 이 `goto`가 필요하지 않다.

### break와 continue도 goto이다

[J03-L03](lesson:J03-L03)에서 본 `break`와 `continue`는 바이트코드에서 `goto`가 된다. 다음은 위 `if` 예시와 같은 프로그램에서 `if-else` 바로 뒤에 오는 `for` 반복이다(`n`은 슬롯 1, `i`는 슬롯 4에 놓인다). 30~31번(`i = 0`)을 생략하고 조건 검사부터 발췌했다.

```java
for (int i = 0; i < 10; i++) {
    if (i == 3) { continue; }
    if (i == 7) { break; }
    n += i;
}
```

```text
      33: iload         4
      35: bipush        10
      37: if_icmpge     70      // i >= 10 이면 반복 종료
      40: iload         4
      42: iconst_3
      43: if_icmpne     49      // i != 3 이면 다음 if로
      46: goto          64      // continue: 갱신(iinc)으로
      49: iload         4
      51: bipush        7
      53: if_icmpne     59
      56: goto          70      // break: 반복 바깥으로
      59: iload_1
      60: iload         4
      62: iadd
      63: istore_1            // n += i
      64: iinc          4, 1   // i++ (continue의 도착점)
      67: goto          33
      70: getstatic     #7     // 반복 다음 문장 println(n + m) (break의 도착점)
```

`continue`는 갱신 `iinc`(64번)로, `break`는 반복 바깥(70번)으로 가는 `goto`이다. [L03에서 그린 도착 지점 지도](lesson:J03-L03)가 명령 수준에서도 그대로 성립하는 것이다. `for`에서 `continue`가 갱신식을 실행하는 것도 이 목적지가 갱신 위치이기 때문이다. `while`이라면 갱신이 본문에 있으므로 `continue`는 조건 검사로 가고, 갱신이 건너뛰어진다.

### switch는 tableswitch 또는 lookupswitch이다

`switch` 문은 `if`를 여러 번 쓴 것과 달리, 전용 명령이 있다. 두 가지이다(JVMS 6장).

- **`tableswitch`**: `case` 값이 연속된 범위일 때 쓴다. 값에서 범위의 최솟값을 빼 인덱스로 삼아 점프 표에서 바로 목적지를 꺼낸다. 값이 몇 개든 표를 한 번 찾아가는 구조이다.
- **`lookupswitch`**: `case` 값이 드문드문할 때 쓴다. (값, 목적지) 쌍을 값 순서로 정렬해 두고 일치하는 값을 찾는다. 명세는 검색 방식을 정하지 않으며 JVM이 효율적으로 찾으면 된다.

다음 `main` 본문을 JDK 17 javac로 컴파일한 결과이다(`a`, `b`, `r`은 슬롯 1, 2, 3이고 `args.length`는 위와 같은 이유로 썼다).

```java
int a = args.length;
int b = a;
int r = 0;
switch (a) {                 // case 1, 2, 3
    case 1: r = 10; break;
    case 2: r = 20; break;
    case 3: r = 30; break;
    default: r = -1;
}
switch (b) {                 // case 1, 100, 10000
    case 1: r += 1; break;
    case 100: r += 2; break;
    case 10000: r += 3; break;
    default: r += 4;
}
System.out.println(r);
```

```text
       7: iload_1           // 선택자 a
       8: tableswitch   { // 1 to 3
                     1: 36
                     2: 42
                     3: 48
               default: 54
          }
      ...
      56: iload_2           // 선택자 b
      57: lookupswitch  { // 3
                     1: 92
                   100: 98
                 10000: 104
               default: 110
          }
```

레이블 1, 2, 3은 `tableswitch`, 1, 100, 10000은 `lookupswitch`가 되었다. 어느 쪽을 쓰느냐는 컴파일러가 정한다. 같은 JDK 17에서 레이블이 1, 4, 9인 `switch`를 컴파일했더니 세 개뿐인데도 `lookupswitch`가 나왔다. 연속성뿐 아니라 값의 간격과 개수에 따른 크기 비용을 javac가 견주어 고르는 것으로 보이며, 정확한 기준은 구현 세부사항이므로 외우지 않아도 된다. 소스 수준에서 기억할 점은 하나이다. **javac는 정수 `switch`를 `case`가 많아져도 비교 명령의 사슬이 아니라 명령 하나(`tableswitch` 또는 `lookupswitch`)로 컴파일한다.** `tableswitch`는 표에서 위치를 바로 계산하고, `lookupswitch`가 정렬된 쌍에서 값을 어떻게 찾는지는 JVM 구현이 정한다. 다만 이 말은 바이트코드 수준의 설명이고, JIT 컴파일러가 실행 중에 만드는 기계어와 분기 예측 같은 하드웨어 수준의 동작은 HotSpot과 CPU의 세부사항이므로 이 교재에서는 단정하지 않는다.

문자열 `switch`와 화살표 `switch` 식이 어떻게 컴파일되는지는 [J03-L01](lesson:J03-L01)의 동작 설명을 참고한다. 이 강의는 정수 `switch`만 다룬다.

### 약수 쌍과 제곱근

반복 횟수를 줄이는 대표 사례가 소수 판별이다. $n \ge 2$가 소수인지 보려면 2부터 $n-1$까지 나누어 떨어지는 수가 있는지 보면 된다. 이 방법은 $n$이 소수이면 본문이 $n-2$번 돈다. 더 줄일 수 있는 근거는 약수가 쌍을 이룬다는 점이다.

$n = d \times e$ 이고 $d \le e$ 이면 $d \times d \le d \times e = n$, 즉 $d \le \sqrt{n}$이다. 따라서 $n$이 합성수라면 $\sqrt{n}$ 이하의 약수(1 제외)가 반드시 하나 있다. 반대로 $\sqrt{n}$ 이하의 수 $d \ge 2$ 중 나누어 떨어지는 것이 없으면 $n$은 소수이다. 큰 약수 $e$가 있다면 짝인 $d = n / e$가 $\sqrt{n}$ 이하에 있으니, 큰 쪽은 볼 필요가 없다.

실행 예제 X01이 두 방식의 횟수를 비교한다. 입력이 10배가 될 때 전체 검사(방식 A)는 약 10배로 늘지만 제곱근 방식(방식 B)은 약 3.16배($\sqrt{10}$)로 늘어난다. 이 차이가 $n$이 커질수록 벌어진다.

### 조건 `i * i <= n`과 오버플로

제곱근까지의 반복은 보통 `d * d <= n`으로 쓴다. `d`가 정수일 때 이 조건은 `d <= √n`과 같다. 그런데 `d`와 `n`이 `int`이면 곱 `d * d`는 `int` 곱셈이라 J02에서 배운 오버플로가 일어날 수 있다. `n`이 `int` 최댓값 근처이면 `d`가 46341일 때 $46341^2 = 2147488281$이 `int` 최댓값 2147483647을 넘어 음수로 순환한다. 조건이 거짓이어야 할 때 참이 되어 반복이 의도보다 오래 이어진다. 해결은 두 가지이다.

- 곱하기 전에 `long`으로 바꾼다: `(long) d * d <= n`. 두 피연산자가 `long`이 되어 곱이 `long`으로 계산된다. `n`이 `long`이면 `d`도 `long`으로 두는 것이 보통이다.
- 곱하지 않는다: `d <= n / d`. 정수 나눗셈이므로 $d \le \lfloor n/d \rfloor$는 $d^2 \le n$과 같은 뜻이다. 곱이 없어 오버플로가 없다. `long` 범위에서 $d^2$ 자체가 `long`을 넘는 큰 `n`에서도 안전하다.

`n`이 `long`일 때 `d * d`가 `long`을 넘으려면 $d$가 약 $3 \times 10^9$을 넘어야 하는데, 이는 $n$이 $9 \times 10^{18}$ 근처일 때의 이야기이므로 `long`의 상한에 가까운 입력에서는 `d <= n / d`가 더 안전하다.

## 실행 예제

{{example:J03-L04-X01}}

`n`이 10배씩 커지는 동안 방식 A의 반복은 1007, 10005, 100001, 1000001회로 거의 정확히 10배씩 늘었다. 방식 B는 30, 99, 315, 999회로 약 3.2배씩 늘었다. 두 방식의 소수 판정 결과(`A=true B=true`)는 모두 같으므로 제곱근까지만 보아도 답이 달라지지 않는다. 입력이 100만 정도에서 A는 100만 번, B는 천 번 정도로 약 1000배 차이가 난다. 시간은 환경에 따라 다르지만 횟수의 이 비율은 환경과 무관하다.

{{example:J03-L04-X02}}

`i`가 46340일 때까지는 `int` 곱과 `long` 곱이 같다. 46341에서 `int` 곱은 `-2147479015`로 순환했고 `long` 곱은 `2147488281`이다. 이어지는 세 줄이 결과이다. `int` 곱으로 쓴 `i * i <= n`은 `true`이지만 제대로 계산한 `(long) i * i <= n`은 `false`이다. `i <= n / i`는 곱을 하지 않고도 `false`로 정확하다. 이 조건이 거짓이어야 할 때 참이 되면 반복은 $\sqrt{n}$을 넘어 계속된다. 그래서 `int` 범위의 큰 수를 다루는 소수 판별은 곱셈 조건에서 틀린 결과나 느린 실행을 낳을 수 있다.

{{example:J03-L04-X03}}

`long` 값으로 소수를 판별한다. 반복 조건 `prime && d <= n / d`에서 `d`와 `n`이 모두 `long`이다. 1과 2는 반복이 한 번도 돌지 않고 판정이 끝난다. 91은 7로 나누어 떨어지는 것을 6번째 시도(d=2..7)에서 찾는다. $10^9 + 7$은 소수이고 31621회, 거의 $\sqrt{10^9 + 7} \approx 31622.8$회이다. $999999999989$는 소수라서 999998회를 모두 돈다. 같은 크기의 $999999999991$은 소수가 아니라서 756번째 시도에서 약수를 찾고 끝난다. 이처럼 **합성수는 일찍 끝나고 소수가 최악의 경우**이다.

이 소수 하나를 $n$회 방식으로 판별하려면 약 $10^{12}$번 나눠야 한다. 1초에 $10^8 \sim 10^9$번 정도의 단순 연산을 한다고 가정하면 수천 초 규모이다. 반면 이 예제는 약 $10^6$번이다. 이것이 [J03-E07](exercise:J03-E07)에서 제한 시간 안에 큰 수가 포함된 구간을 세려면 제곱근 방식이 필요한 이유이다. 이 예제는 한 수의 판별까지만 보이며, 구간을 훑으며 개수를 세는 부분은 실습에서 직접 설계한다.

{{example:J03-L04-X04}}

입력은 세 줄이고 공백과 줄바꿈이 섞여 있다. 값은 `3 5 8`, `10`, `-2`이다. `Scanner`는 공백과 줄바꿈을 모두 같은 구분자로 취급하므로 `hasNextInt()`가 다섯 번 `true`를 돌려주고, 그다음 읽을 토큰이 없어서 `false`가 되어 반복이 끝난다. 개수는 5, 합은 24이다. 입력에 몇 개가 들어올지 코드가 알 필요가 없다.

입력의 끝(EOF, end of file)은 "더 읽을 데이터가 없다"는 뜻이다. 파일에서는 파일의 끝이고, 프로그램을 터미널에서 직접 실행할 때는 사용자가 끝을 알려야 한다. 보통 유닉스 계열 터미널에서는 Ctrl+D, Windows 콘솔에서는 Ctrl+Z 뒤 Enter로 보낸다. 이 플랫폼은 예제나 채점에 주어진 입력 문자열을 표준 입력으로 전달하고 끝나면 닫으므로, 입력 문자열이 끝난 자리가 EOF이다.

{{example:J03-L04-X05}}

`hasNextInt()`는 EOF에서만 `false`가 되는 것이 아니라 **다음 토큰이 정수가 아닐 때도** `false`이다. 입력이 두 줄 `12 abc 7`과 `x9 4`일 때 `hasNextInt()`만으로 반복하면 `12`에서 `abc`를 만나는 순간 반복이 조용히 끝나 `7`과 `4`를 읽지 못한다. 이 예제는 바깥 조건을 `hasNext()`로 두고 안에서 `hasNextInt()`로 종류를 나눈다. 정수 아닌 토큰은 `next()`로 읽어 소비해야 하는데, 소비하지 않으면 같은 토큰을 영원히 보게 되어 무한 루프가 된다. 결과는 정수 3개(`12`, `7`, `4`)와 기타 2개(`abc`, `x9`)이다. 입력 형식이 보장될 때는 `hasNextInt()` 하나로 충분하지만, 형식이 깨질 수 있는 입력에서는 이렇게 종류를 가려야 한다.

## 오류 예제

{{example:J03-L04-X06}}

입력은 개수 `3`과 값 `10 20` 두 개뿐이다. 코드는 값이 세 개 있다고 믿고 반복한다. 실행하면 두 번째 값까지는 합이 출력되고 세 번째 `nextInt()`에서 예외로 끝난다.

```text
0번째까지 합=10
1번째까지 합=30
Exception in thread "main" java.util.NoSuchElementException
	at java.base/java.util.Scanner.throwFor(Scanner.java:937)
	at java.base/java.util.Scanner.next(Scanner.java:1594)
	at java.base/java.util.Scanner.nextInt(Scanner.java:2258)
	at java.base/java.util.Scanner.nextInt(Scanner.java:2212)
	at Main.main(Main.java:9)
```

앞의 두 줄이 표준 출력이고 예외 정보는 표준 오류이다. 스택 트레이스의 내부 줄 번호는 JDK 구현에 따라 다를 수 있다. 읽을 토큰이 더 없을 때 `nextInt()`가 `NoSuchElementException`을 던지는 것이 원인이다. 입력 형식의 약속이 어긋났을 때 두 방식이 다르게 실패한다는 점을 눈여겨보자.

| 방식 | 입력이 약속보다 모자랄 때 | 입력이 약속보다 많을 때 |
|---|---|---|
| 개수 먼저(`for`) | 예외로 종료 | 초과분을 읽지 않고 무시 |
| EOF까지(`while`) | 있는 만큼만 처리하고 정상 종료 | 전부 처리 |

어느 방식이 옳은지는 문제의 입력 형식이 정한다. 약속된 개수를 믿는 코드는 약속이 지켜지지 않으면 예외로 드러나고, EOF까지 읽는 코드는 잘못된 입력도 조용히 처리할 수 있다. 예외 처리는 J08에서 다루므로, 지금은 "입력 형식을 확인하고 그에 맞는 읽기 방식을 고른다"까지를 목표로 한다.

## 흔한 오해와 실패 원인

**오해 1. "`for`가 `while`보다 빠르다(또는 느리다)."**
소스의 표현이 다를 뿐 JDK 17 javac의 결과는 같은 명령열이었다. 속도를 정하는 것은 반복 횟수와 본문의 일이다. 어떤 문법을 쓸지는 가독성으로 고른다.

**오해 2. "소스의 `<`는 바이트코드에서도 `<` 점프이다."**
점프 명령은 반복이나 분기를 **벗어나는** 조건으로 쓰이는 일이 많아 소스의 조건과 반대(`<`가 `if_icmpge`)로 보인다. 읽을 때는 "이 점프가 실행되면 어디로 가는가"부터 본다.

**오해 3. "`switch`는 항상 `if-else`보다 빠르다."**
바이트코드에서 `tableswitch`/`lookupswitch`는 한 번의 탐색이지만, 실제 속도는 JIT 컴파일과 하드웨어에 달려 있어 일반론으로 단정할 수 없다. 이 교재에서는 `switch`를 속도가 아니라 의도가 드러나는 표현이라는 이유로 고른다.

**오해 4. "`i * i <= n`은 `int`에서도 언제나 안전하다."**
`n`이 크면 `i * i`가 오버플로해 조건이 틀어진다. `long`으로 올려서 곱하거나 `i <= n / i`를 쓴다.

**오해 5. "제곱근까지만 보면 소수가 아닐 수 있는 수를 놓친다."**
합성수는 반드시 $\sqrt{n}$ 이하의 약수를 가지므로 놓치지 않는다. 쌍의 작은 쪽만 보는 것이다.

**오해 6. "`hasNextInt()`가 `false`이면 입력이 끝난 것이다."**
정수가 아닌 토큰이 와도 `false`이다. 끝났는지가 중요하면 `hasNext()`로 따로 확인한다.

**오해 7. "시간이 짧게 걸렸으니 코드가 효율적이다."**
작은 입력에서는 비효율적인 코드도 빠르다. 입력이 10배가 되었을 때 반복 횟수가 몇 배가 되는지를 보면 큰 입력에서의 거동을 예측할 수 있다.

**실패 원인 점검 순서.** "시간 초과"가 나면 첫째, 가장 안쪽 반복의 횟수를 입력 크기 $n$의 식으로 세어 본다. 둘째, 조기 종료나 범위 줄이기(제곱근)가 가능한지 본다. 셋째, `int`로 곱하거나 더하는 곳에 오버플로가 없는지 본다. 입력을 읽는 반복에서 끝나지 않으면, 토큰을 소비하는지와 종료 조건이 EOF인지 개수인지를 확인한다.

## 실무 적용과 한계

바이트코드를 직접 읽는 일은 일상적이지 않다. 하지만 컴파일러가 소스를 어떻게 푸는지 알면 "소스의 구조는 편의이고 실행은 점프의 연속"이라는 모형이 생긴다. 이 모형은 `break`/`continue`의 의미, `switch`의 fall-through, 무한 루프의 원인을 직관적으로 설명한다. 디버깅에서 줄 번호와 실제 실행이 어긋나 보일 때도 도움이 된다.

반복 비용 계산은 실무에서 훨씬 자주 쓰인다. 데이터가 커질 때 한 기능이 느려지는 원인의 상당수는 중첩 반복이나 불필요한 전체 훑기이다. 처리할 항목이 $n$개일 때 $n^2$번 도는 코드는 $n = 10^5$에서 $10^{10}$번이 되어 현실적이지 않다. 횟수를 식으로 세는 습관은 이런 문제를 코드를 돌리기 전에 찾아 준다. 소수와 약수 문제의 $\sqrt{n}$ 한계는 암호학과 수학 라이브러리에서 더 정교한 방법으로 이어지지만, 여기서 배운 약수 쌍의 대칭성이 출발점이다.

한계도 분명하다. 이 강의의 비용 모형은 "본문 한 번의 비용이 일정하다"는 가정에 의존한다. 실제 시간은 JIT 컴파일, 캐시, 분기 예측 같은 요소의 영향을 받으며 이는 HotSpot과 하드웨어 세부사항이어서 반복 횟수만으로는 설명하지 못한다. 또한 이 강의의 바이트코드 발췌는 JDK 17 javac의 결과이며 다른 버전에서는 달라질 수 있다. 

## 자기 설명 확인 문제

**Q1.** `for (int i = 0; i < 3; i++)`의 조건 검사가 `javap -c`에서 `if_icmpge`로 나타나는 이유는 무엇인가? `goto`는 무엇을 하는가?

<details><summary>모범 설명 보기</summary>

점프 명령은 "조건이 참이면 목적지로 이동"하는 방식이고, javac는 반복 본문을 조건 검사 바로 뒤에 놓는다. 조건이 참(`i < 3`)이면 점프하지 않고 본문으로 떨어지고, 반복을 끝내야 할 때(`i >= 3`)만 반복 바깥으로 점프하도록 조건을 뒤집은 `if_icmpge`를 쓴다. 본문과 갱신이 끝나면 `goto`가 조건 검사 위치로 되돌아가 같은 과정을 되풀이한다. 이 명령 선택은 javac 구현에 속하며 명세가 정한 유일한 방식은 아니다.

</details>

**Q2.** 소수 판별에서 $\sqrt{n}$까지만 나누어도 충분한 이유를 약수의 쌍으로 설명하라.

<details><summary>모범 설명 보기</summary>

합성수 $n$이 $n = d \times e$ ($2 \le d \le e$)로 쓰이면 $d \times d \le d \times e = n$이므로 $d \le \sqrt{n}$이다. 즉 합성수는 작은 쪽 약수가 항상 $\sqrt{n}$ 이하에 있다. 그러므로 2부터 $\sqrt{n}$까지 나누어 떨어지는 수가 없으면 합성수일 수 없고 소수이다. 큰 쪽 약수는 짝이 되는 작은 쪽 약수로 이미 확인되므로 따로 볼 필요가 없다.

</details>

**Q3.** `int` 변수 `i`, `n`에서 `i * i <= n` 대신 `i <= n / i`를 쓰면 어떤 문제를 피하는가? 왜 같은 결과를 내는가?

<details><summary>모범 설명 보기</summary>

`i * i`는 `int` 곱셈이라 값이 `int` 범위를 넘으면 음수 등으로 순환(오버플로)해 조건이 잘못 참이 될 수 있다. `n / i`는 곱을 하지 않아 오버플로가 없다. `i`가 양의 정수일 때 $i^2 \le n$과 $i \le n/i$(실수 나눗셈)는 같은 조건이고, 정수 나눗셈 $\lfloor n/i \rfloor$에서도 $i$가 정수이므로 $i \le n/i$일 때와 $i \le \lfloor n/i \rfloor$일 때가 같아 결과가 같다. 곱셈을 쓰고 싶으면 `(long) i * i`처럼 먼저 `long`으로 바꿔야 한다.

</details>

**Q4.** 입력이 10배 커질 때 $n$회 방식과 $\sqrt{n}$회 방식의 반복 횟수는 각각 대략 몇 배가 되는가? 이 차이가 왜 중요한가?

<details><summary>모범 설명 보기</summary>

$n$회 방식은 10배가 되고 $\sqrt{n}$회 방식은 $\sqrt{10} \approx 3.16$배가 된다(실행 예제 X01에서 99, 315, 999회로 확인했다). 입력이 클수록 두 방식의 격차가 벌어져 100만 규모에서 약 1000배, $10^{12}$ 규모에서는 약 100만 배 차이가 난다. 이 차이가 작은 입력에서는 눈에 안 띄지만, 큰 입력에서는 제한 시간 안에 끝나는지를 가른다.

</details>

**Q5.** `while (sc.hasNextInt())`와 "첫 줄의 개수 $n$만큼 `for`로 읽기"는 입력이 약속과 다를 때 각각 어떻게 실패하는가?

<details><summary>모범 설명 보기</summary>

개수 먼저 방식은 값이 모자라면 `nextInt()`가 `NoSuchElementException`을 던지고, 값이 더 많으면 초과분을 읽지 않고 무시한다. EOF까지 읽는 방식은 모자라도 있는 만큼 처리하고 끝나며, 정수가 아닌 토큰이 끼면 `hasNextInt()`가 `false`가 되어 그 앞까지만 처리하고 조용히 끝난다. 두 방식 모두 "약속이 지켜진다"는 가정 위에서 안전하고, 어떤 것이 옳은지는 문제의 입력 형식이 정한다.

</details>

## 관련 실습

- [J03-E07 제곱근 범위 시도 나눗셈으로 구간 소수 세기](exercise:J03-E07): 이 강의의 약수 쌍 논증, 반복 횟수 분석, `long` 사용을 합쳐 큰 수가 포함된 구간의 소수를 제한 시간 안에 센다. X01~X03을 먼저 이해하고 풀면 된다. 이 강의는 한 수의 판별까지만 보였으므로 구간을 훑는 설계는 직접 해야 한다.
- [J03-E03 숫자 맞히기 판정기 구현](exercise:J03-E03): 정답을 맞히거나 입력이 끝날 때까지 읽는 반복의 종료 조건을 설계한다. X04, X05의 `hasNextInt()`와 `hasNext()` 사용법이 쓰인다.

권장 순서는 E03으로 입력 읽기 반복을 먼저 익힌 뒤 E07로 반복 횟수 분석을 연습하는 것이다. E07에서 시간 초과가 나면 가장 안쪽 반복의 횟수를 $n$의 식으로 세어 보고 `int`로 곱하는 곳이 없는지 확인한다. 이후 [배열, 문자열, 메모리 구조](unit:J04) 단원으로 이어진다.

## 참고 자료

- [The Java Virtual Machine Specification, Java SE 17, Chapter 3. Compiling for the Java Virtual Machine](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-3.html): 제어 구조를 JVM 명령으로 옮기는 예시. 3.2절의 `for` 사례, 3.5절의 추가 제어 구조 사례, 3.10절의 `switch` 컴파일.
- [The Java Virtual Machine Specification, Java SE 17, Chapter 6. The Java Virtual Machine Instruction Set](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-6.html): `if_icmp<cond>`, `goto`, `tableswitch`, `lookupswitch`의 정의.
- [The Java Language Specification, Java SE 17, Chapter 14. Blocks, Statements, and Patterns](https://docs.oracle.com/javase/specs/jls/se17/html/jls-14.html): `if`, `switch`, 반복문의 실행 의미.
- [Java SE 17 API: java.util.Scanner](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Scanner.html): `hasNext`, `hasNextInt`, `nextInt`의 계약.
