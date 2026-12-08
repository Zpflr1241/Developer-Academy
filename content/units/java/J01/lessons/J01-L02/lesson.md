---
id: J01-L02
unit: J01
title: javac와 바이트코드
order: 2
summary: 소스 파일 이름과 public 클래스 이름의 규칙, javac가 구문 분석·이름과 타입 검사·바이트코드 생성 순서로 일하기 때문에 생기는 오류 보고 순서, class 파일의 구조(매직 넘버, 버전, 상수 풀, 메서드와 Code 속성), javap -c 출력을 피연산자 스택과 지역 변수 슬롯으로 한 줄씩 추적하는 방법을 다룬다.
objectives:
  - public 최상위 클래스와 소스 파일 이름의 규칙을 설명하고 위반했을 때의 javac 메시지를 읽어 고친다
  - javac의 처리 단계를 근거로 구문 오류와 타입 오류가 함께 있을 때 어떤 오류가 먼저 보고되는지 예측한다
  - class 파일의 매직 넘버, 버전, 상수 풀, 메서드의 Code 속성이 각각 무엇을 담는지 javap -v 출력에서 찾는다
  - javap -c 출력의 iconst, istore, iload, iadd, getstatic, invokevirtual을 피연산자 스택과 지역 변수 슬롯의 변화로 추적한다
  - 컴파일 오류와 런타임 오류가 생기는 시점의 차이를 javac가 볼 수 있는 정보의 범위로 설명한다
prerequisites: [J01-L01]
estimated_minutes: 55
related_exercises: [J01-E03]
examples: [J01-L02-X01, J01-L02-X02, J01-L02-X03, J01-L02-X04, J01-L02-X05]
references:
  - {title: "The Java Language Specification, Java SE 17, Chapter 7. Packages and Modules (7.6 Top Level Class and Interface Declarations)", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-7.html"}
  - {title: "The Java Virtual Machine Specification, Java SE 17, Chapter 2. The Structure of the Java Virtual Machine (2.6 Frames)", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-2.html"}
  - {title: "The Java Virtual Machine Specification, Java SE 17, Chapter 4. The class File Format", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-4.html"}
  - {title: "The Java Virtual Machine Specification, Java SE 17, Chapter 6. The Java Virtual Machine Instruction Set", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-6.html"}
  - {title: "JDK 17 Tool Specifications: javac", url: "https://docs.oracle.com/en/java/javase/17/docs/specs/man/javac.html"}
  - {title: "JDK 17 Tool Specifications: javap", url: "https://docs.oracle.com/en/java/javase/17/docs/specs/man/javap.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 소스 파일 이름과 `public` 클래스 이름이 어긋났을 때 `javac`가 내는 메시지를 읽고, 무엇을 어느 쪽으로 맞춰야 하는지 판단한다.
- `javac`가 소스를 처리하는 순서(구문 분석 → 이름과 타입 검사 → 바이트코드 생성)를 근거로, 오류가 여러 종류 섞여 있을 때 무엇이 먼저 보고되는지 예측한다.
- `javap -v` 출력에서 매직 넘버, class 파일 버전, 상수 풀, 메서드의 `Code` 속성을 찾아 각각이 무엇을 담는지 말한다.
- `javap -c` 출력을 한 줄씩 따라가며 피연산자 스택과 지역 변수 슬롯이 어떻게 바뀌는지 표로 그린다.
- 어떤 오류는 컴파일할 때, 어떤 오류는 실행할 때 드러나는 이유를 설명한다.

## 선수 지식

- [Java 플랫폼과 JDK의 구성](lesson:J01-L01): `javac`가 `.java`를 `.class`로 바꾸고 JVM이 class 파일을 실행한다는 흐름, `javap`의 용도, 명세(JLS, JVMS)와 구현의 구분.
- 예제는 `int a = 2;`처럼 정수 변수에 값을 넣고 더하는 문장을 쓴다. `int`가 32비트 정수형이고 `=`가 오른쪽 값을 왼쪽 변수에 넣는다는 정도만 알면 된다. 변수와 자료형의 정식 설명은 J02에서 한다. `"three"`처럼 큰따옴표로 감싼 것은 문자열 값이며 `String`은 J04에서 다룬다. 여기서는 주어진 형태를 그대로 사용한다.
- 프로그램의 틀(`public class Main`, `public static void main(String[] args)`)은 앞 강의와 같다. 클래스는 J06, 메서드는 J05, `main`의 시그니처는 [클래스 로딩과 프로그램 실행](lesson:J01-L03)에서 다룬다.

## 개념과 배경

### 컴파일러는 번역기이자 검사기다

`javac`가 하는 일은 두 가지다. 하나는 **검사**다. 소스가 JLS가 정한 올바른 프로그램인지 확인하고, 아니면 컴파일 오류를 보고한다. 다른 하나는 **번역**이다. 올바른 프로그램을 JVM의 명령 집합인 바이트코드로 바꾸어 class 파일에 쓴다. 검사를 통과하지 못한 클래스는 번역 결과(class 파일)가 나오지 않고, 컴파일 전체가 실패로 끝난다.

컴파일 시점에 검사를 많이 할수록 실행하기 전에 잡히는 결함이 늘어난다. Java는 모든 변수와 식의 타입이 컴파일 시점에 정해지는 정적 타입 언어라서, 정수 변수에 문자열을 넣거나 없는 메서드를 부르는 실수를 실행 전에 거부한다. 반면 실행 중의 값에 따라 달라지는 문제(0으로 나누기, 배열 범위를 넘는 인덱스)는 `javac`가 일반적으로 알 수 없으므로 JVM이 실행 중에 검사한다.

JLS는 어떤 프로그램이 컴파일 오류인지를 정한다. 그러나 컴파일러가 오류를 어떤 순서로, 몇 개까지, 어떤 문구로 보고하는지는 정하지 않는다. 이 강의에서 보는 오류 보고 순서와 메시지 문구는 **javac 구현의 동작**이다. 이 플랫폼과 대부분의 실무 빌드가 `javac`를 쓰므로 그 동작을 알아 두면 오류를 읽는 속도가 빨라진다.

### 바이트코드와 스택 기계

바이트코드는 JVM이 실행하는 명령의 나열이다. 각 명령은 1바이트 크기의 연산 코드(opcode)로 시작하고 필요하면 피연산자 바이트가 뒤따른다(JVMS 2.11). 명령의 단위가 바이트라는 점이 "바이트코드"라는 이름과 이어진다.

JVM은 **스택 기계**로 정의되어 있다. CPU처럼 이름 붙은 레지스터에 값을 넣고 연산하는 대신, 메서드를 실행할 때마다 만들어지는 **프레임(frame)** 안의 두 저장소를 쓴다(JVMS 2.6).

- **지역 변수 배열**: 번호(슬롯)로 접근하는 칸들. 메서드의 매개변수와 지역 변수가 놓인다. `static` 메서드는 첫 매개변수가 0번 슬롯에 들어간다.
- **피연산자 스택**: 계산 중인 값을 잠시 쌓아 두는 스택. 명령은 스택 위에서 값을 꺼내(pop) 계산하고 결과를 다시 올린다(push).

`a + b` 같은 계산은 "a를 올린다, b를 올린다, 위의 두 값을 꺼내 더해서 올린다"로 표현된다. 명령이 피연산자의 위치를 일일이 적지 않아도 되므로 class 파일이 작아지고, 실제 CPU의 레지스터 수와 무관하게 정의할 수 있어 어느 플랫폼의 JVM이든 같은 명령을 해석할 수 있다.

## 문법과 사용법

### 소스 파일 이름과 public 클래스 이름

`.java` 파일 하나는 하나의 컴파일 단위다. 한 파일에 최상위 클래스를 여러 개 둘 수 있지만, `javac`는 다음 규칙을 강제한다.

- `public`으로 선언한 최상위 클래스는 **이름이 같은 파일**(`클래스이름.java`)에 있어야 한다. 대소문자까지 같아야 한다.
- 따라서 한 파일에 `public` 최상위 클래스는 최대 하나다.
- `public`이 아닌 최상위 클래스는 파일 이름과 달라도 컴파일된다. 그래도 클래스마다 별도의 `.class` 파일이 만들어진다. `Main.java` 안에 `public class Main`과 `class Helper`를 함께 쓰면 `Main.class`와 `Helper.class` 두 파일이 생긴다.

명세의 근거는 JLS 7.6이다. JLS는 패키지를 파일 시스템에 저장하는 환경에서 "public 클래스가 그 이름의 파일에 없으면 컴파일 오류로 하는 제한"을 **호스트 시스템이 선택해 강제할 수 있다**고 적고 있다. 즉 이 규칙은 모든 Java 구현에 필수인 언어 규칙이라기보다 명세가 허용한 제한이고, `javac`는 이를 강제한다. 실무에서는 public이 아닌 클래스도 클래스 하나에 파일 하나를 두는 것이 관례다. 클래스 이름으로 파일을 바로 찾을 수 있기 때문이다.

이 플랫폼은 진입점 파일 이름을 항상 `Main.java`로 정해 두므로 그 안의 public 클래스 이름은 `Main`이어야 한다. `Main.java` 안의 클래스 이름을 `Hello`로 바꾸어 실행하면 플랫폼은 다음 메시지를 보여 준다.

```text
src/Main.java:1: error: class Hello is public, should be declared in a file named Hello.java
public class Hello {
       ^
1 error
```

메시지는 "클래스 이름에 맞게 파일 이름을 바꾸라"고 제안하지만, 이 플랫폼에서는 파일 이름을 바꿀 수 없으므로 클래스 이름을 `Main`으로 되돌리는 것이 올바른 수정이다. 같은 파일에서 `public class main`처럼 대소문자만 다르게 써도 `class main is public, should be declared in a file named main.java`가 나온다.

### javac 사용법

```text
javac Main.java                   # 현재 디렉터리에 Main.class 생성
javac -d out Main.java Util.java  # 여러 파일을 함께 컴파일하고 결과를 out/에 둔다
javac -encoding UTF-8 Main.java   # 소스 파일의 문자 집합을 지정한다
```

여러 파일을 한 번에 넘기면 `javac`는 그 파일들을 한 묶음으로 검사한다. 한 파일에만 오류가 있어도 묶음 전체의 컴파일이 실패한 것으로 끝나므로, 플랫폼에서 파일 하나의 오류 때문에 다른 파일까지 실행되지 않는 일이 생긴다.

### javap 사용법

`javap`는 class 파일을 읽어 사람이 볼 수 있는 형태로 출력하는 역어셈블러다. 소스 파일이 없어도 class 파일만 있으면 된다.

```text
javap Main         # 클래스의 선언부(메서드 시그니처)만
javap -c Main      # 각 메서드의 바이트코드 명령
javap -v Main      # 버전, 상수 풀, 속성까지 전부
javap -p -c Main   # private 멤버까지 포함
```

`javac`는 옵션을 주지 않으면 줄 번호 정보(`LineNumberTable`)와 소스 파일 이름은 class 파일에 넣지만 지역 변수 이름 정보(`LocalVariableTable`)는 넣지 않는다. `javac -g`로 컴파일하면 변수 이름도 들어가고 `javap -l`로 볼 수 있다. 이 강의의 `javap` 출력은 모두 이 과정의 제작 환경에서 JDK 17.0.20의 `javac`(옵션 `-encoding UTF-8`만 사용)로 컴파일한 class 파일에서 얻은 것이다. **어떤 명령을 골라 쓰는지, 상수 풀 번호가 몇 번인지는 `javac` 구현이 정한다.** 다른 버전이나 다른 컴파일러에서는 출력이 조금 다를 수 있다.

## 동작 원리

### javac의 처리 단계

```mermaid
flowchart LR
  SRC["Main.java"] --> P["1. 구문 분석: 토큰과 문장 구조 확인"]
  P -->|"구문 오류 있음"| E1["구문 오류 보고 후 중단"]
  P -->|"통과"| A["2. 이름과 타입 검사: 변수·메서드 찾기, 타입 맞추기"]
  A -->|"오류 있음"| E2["이름·타입 오류 보고 후 중단"]
  A -->|"통과"| G["3. 바이트코드 생성"]
  G --> CLS["Main.class"]
```

1. **구문 분석(parsing)**: 글자를 토큰(키워드, 이름, 숫자, 기호)으로 나누고, 토큰의 배열이 문법에 맞는 구조(클래스, 메서드, 문장, 식)를 이루는지 확인한다. 세미콜론 누락, 짝이 맞지 않는 괄호가 여기서 걸린다. 이 단계는 이름의 뜻을 모른다. `int count = "three";`는 "타입 이름, 변수 이름, `=`, 식, `;`"라는 올바른 구조이므로 통과한다.
2. **이름과 타입 검사**: 각 이름이 무엇을 가리키는지 찾고(선언되지 않은 변수, 없는 메서드는 `cannot find symbol`), 식의 타입을 계산해 규칙에 맞는지 본다(`incompatible types`). `javac` 내부에서는 이 일 뒤에 변수가 값을 받기 전에 쓰이지 않는지 같은 흐름 검사도 이어진다(J02에서 다룬다).
3. **바이트코드 생성**: 검사를 모두 통과한 프로그램을 JVM 명령으로 번역해 class 파일을 쓴다.

관찰 가능한 결과는 이렇다. `javac`는 **구문 오류가 하나라도 있으면 그 뒤 단계로 넘어가지 않는다.** 그래서 구문 오류를 고치기 전에는 그 아래 숨어 있는 이름·타입 오류가 보고되지 않는다. 같은 단계 안에서는 가능한 한 계속 검사해 오류를 여러 개 보고한다. 세미콜론이 두 군데 빠진 소스는 `';' expected` 두 개와 `2 errors`를, 타입 오류와 선언되지 않은 변수가 함께 있는 소스는 `incompatible types`와 `cannot find symbol`을 함께 보고한다(플랫폼에서 확인한 결과다). 이 순서는 JLS가 정한 것이 아니라 `javac`의 설계다.

### class 파일의 구조

JVMS 4장은 class 파일을 정해진 순서의 바이트 나열로 정의한다. 아래 "실행 예제"의 J01-L02-X01을 컴파일한 `Main.class`의 처음 10바이트는 다음과 같다.

```text
ca fe ba be 00 00 00 3d 00 1b
```

| 순서 | 항목 | 이 파일의 값 | 의미 |
|---|---|---|---|
| 1 | magic (4바이트) | `ca fe ba be` | class 파일임을 표시하는 고정 값 `0xCAFEBABE` |
| 2 | minor_version (2바이트) | `00 00` | 부 버전 0 |
| 3 | major_version (2바이트) | `00 3d` | 주 버전 61 = Java 17. 앞 강의의 `java.class.version` 61.0과 같은 값 |
| 4 | constant_pool_count (2바이트) | `00 1b` | 27. 상수 풀 항목은 #1부터 #26까지 |
| 5 | 상수 풀 | | 클래스·메서드·필드 이름, 문자열, 큰 상수 |
| 6 | access_flags, this_class, super_class | | `public` 여부, 이 클래스와 부모 클래스(`java/lang/Object`) |
| 7 | interfaces, fields | | 구현한 인터페이스, 필드 목록 |
| 8 | methods | | 메서드마다 이름, 시그니처, `Code` 속성 |
| 9 | attributes | | 소스 파일 이름(`SourceFile`) 등 |

`javap -v Main`의 앞부분에서 같은 정보를 읽을 수 있다(발췌).

```text
  minor version: 0
  major version: 61
  flags: (0x0021) ACC_PUBLIC, ACC_SUPER
  this_class: #19                         // Main
  super_class: #2                         // java/lang/Object
Constant pool:
   #7 = Fieldref           #8.#9          // java/lang/System.out:Ljava/io/PrintStream;
   #8 = Class              #10            // java/lang/System
   #9 = NameAndType        #11:#12        // out:Ljava/io/PrintStream;
  #13 = Methodref          #14.#15        // java/io/PrintStream.println:(I)V
```

**상수 풀**은 class 파일 안의 표다. 바이트코드 명령은 다른 클래스의 필드나 메서드를 메모리 주소가 아니라 이 표의 번호로 가리킨다. `#7`은 "`java/lang/System` 클래스의 `out`이라는 이름, `Ljava/io/PrintStream;` 타입의 필드"라는 **기호 참조**다. 실제 메모리 위치는 JVM이 실행 중에 이 이름을 풀어서(해석해서) 찾는다. 이 해석 과정은 [클래스 로딩과 프로그램 실행](lesson:J01-L03)과 이어진다.

`#13`의 `(I)V`는 메서드 서술자(descriptor)다. 괄호 안이 매개변수 타입(`I` = `int`), 괄호 뒤가 반환 타입(`V` = `void`)이다. `println`은 매개변수 타입별로 여러 개가 있는데, `javac`는 인자 `sum`이 `int`라는 것을 보고 컴파일 시점에 `println(int)`를 골라 서술자로 박아 둔다.

메서드마다 붙는 **`Code` 속성**에는 바이트코드 명령뿐 아니라 그 메서드의 프레임 크기가 들어 있다.

```text
  public static void main(java.lang.String[]);
    descriptor: ([Ljava/lang/String;)V
    flags: (0x0009) ACC_PUBLIC, ACC_STATIC
    Code:
      stack=2, locals=4, args_size=1
      ...
      LineNumberTable:
        line 5: 0
        line 6: 2
        line 7: 4
        line 8: 8
        line 9: 15
```

`stack=2`는 피연산자 스택이 최대 두 칸까지 쓰인다는 뜻이고 `locals=4`는 지역 변수 슬롯이 0번부터 3번까지 네 칸이라는 뜻이다. 둘 다 `javac`가 컴파일 시점에 계산해 적어 두며, JVM은 이 값으로 프레임을 만든다. `LineNumberTable`은 "소스 5번 줄은 바이트코드 0번 위치부터"처럼 소스 줄과 바이트코드 위치를 잇는 표다. 실행 중 예외가 났을 때 스택 트레이스에 `Main.java:9` 같은 줄 번호가 찍히는 것은 이 표 덕분이다.

### javap -c로 스택 명령 읽기

J01-L02-X01의 `main`을 `javap -c`로 보면 다음과 같다(실제 출력에서 `main` 부분만 발췌).

```text
  public static void main(java.lang.String[]);
    Code:
       0: iconst_2
       1: istore_1
       2: iconst_3
       3: istore_2
       4: iload_1
       5: iload_2
       6: iadd
       7: istore_3
       8: getstatic     #7                  // Field java/lang/System.out:Ljava/io/PrintStream;
      11: iload_3
      12: invokevirtual #13                 // Method java/io/PrintStream.println:(I)V
      15: return
```

왼쪽 숫자는 명령이 `Code` 안에서 시작하는 바이트 위치다. `getstatic`처럼 피연산자(상수 풀 번호 2바이트)를 가진 명령은 3바이트를 차지하므로 다음 위치가 8에서 11로 건너뛴다. `iload`, `istore`, `iadd`처럼 값의 타입별로 나뉜 명령은 이름의 첫 글자가 다루는 값의 타입이다. `i`는 `int`, `a`는 참조(reference)다. `getstatic`, `invokevirtual`, `return`처럼 타입 글자가 없는 명령도 있다. 이름 끝의 `_1`, `_2`는 슬롯 번호를 명령 안에 품은 짧은 형태다.

| 위치 | 명령 | 하는 일 | 실행 후 피연산자 스택 (왼쪽이 바닥) | 실행 후 지역 변수 [0, 1, 2, 3] |
|---|---|---|---|---|
| 시작 | | `main` 프레임 생성, 0번 슬롯에 `args` | [ ] | [args, -, -, -] |
| 0 | `iconst_2` | 정수 상수 2를 스택에 올린다 | [2] | [args, -, -, -] |
| 1 | `istore_1` | 스택 맨 위 정수를 꺼내 1번 슬롯(`a`)에 저장 | [ ] | [args, 2, -, -] |
| 2 | `iconst_3` | 정수 상수 3을 올린다 | [3] | [args, 2, -, -] |
| 3 | `istore_2` | 꺼내서 2번 슬롯(`b`)에 저장 | [ ] | [args, 2, 3, -] |
| 4 | `iload_1` | 1번 슬롯의 값을 복사해 올린다 | [2] | [args, 2, 3, -] |
| 5 | `iload_2` | 2번 슬롯의 값을 복사해 올린다 | [2, 3] | [args, 2, 3, -] |
| 6 | `iadd` | 위의 두 정수를 꺼내 더한 값을 올린다 | [5] | [args, 2, 3, -] |
| 7 | `istore_3` | 꺼내서 3번 슬롯(`sum`)에 저장 | [ ] | [args, 2, 3, 5] |
| 8 | `getstatic #7` | 정적 필드 `System.out`의 값(`PrintStream` 객체에 대한 참조)을 올린다 | [out] | [args, 2, 3, 5] |
| 11 | `iload_3` | 3번 슬롯의 값을 올린다 | [out, 5] | [args, 2, 3, 5] |
| 12 | `invokevirtual #13` | 인자 5와 대상 `out`을 꺼내 `out.println(5)`를 호출한다. 반환형이 `void`라 아무것도 올리지 않는다 | [ ] | [args, 2, 3, 5] |
| 15 | `return` | `main`을 끝내고 프레임을 버린다 | | |

스택 깊이가 가장 깊은 순간은 위치 5 이후([2, 3])와 위치 11 이후([out, 5])의 두 칸이다. `Code` 속성의 `stack=2`와 일치한다. 사용한 슬롯은 0~3번이므로 `locals=4`다.

`iadd` 직전과 직후의 프레임을 그림으로 보면 다음과 같다.

```mermaid
flowchart LR
  subgraph BEFORE["위치 6 실행 전"]
    L1["지역 변수: 0=args, 1=2, 2=3, 3=비어 있음"]
    S1["피연산자 스택: 위=3, 아래=2"]
  end
  subgraph AFTER["위치 6 iadd 실행 후"]
    L2["지역 변수: 변화 없음"]
    S2["피연산자 스택: 5"]
  end
  BEFORE -->|"두 값을 꺼내 더한 결과를 올림"| AFTER
```

`iload`는 슬롯의 값을 **복사**해 올리므로 슬롯은 비지 않는다. 반대로 `istore`는 스택에서 값을 **꺼내** 슬롯에 쓰므로 스택이 줄어든다. 이 대칭을 기억하면 나머지 명령은 이름에서 대부분 짐작할 수 있다. 각 명령의 정확한 정의는 JVMS 6장에 명령별로 정리되어 있다.

### 컴파일 오류가 생기는 시점

`javac`가 볼 수 있는 것은 소스 코드뿐이다. 그래서 **소스만 보고 판정할 수 있는 문제**가 컴파일 오류가 된다. 문장 구조가 틀린 것, 선언되지 않은 이름, 맞지 않는 타입이 그렇다. 반면 변수에 실제로 어떤 값이 들어오는지는 대개 실행해 봐야 정해진다. [앞 강의](lesson:J01-L01)의 0으로 나누기처럼 값에 따라 실패하는 연산은 문법과 타입이 올바르면 컴파일을 통과하고, JVM이 그 명령을 실행하는 순간 예외로 드러난다. 메시지만 보고 두 종류를 가려내는 연습은 [플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)와 [J01-E02 컴파일 오류와 런타임 오류 구분](exercise:J01-E02)에서 한다.

## 실행 예제

{{example:J01-L02-X01}}

출력은 `5` 한 줄이지만, 이 예제의 요점은 그 `5`가 만들어지는 과정이다. 앞 절의 표가 바로 이 프로그램의 실행 과정이다. 소스의 `int a = 2;`는 `iconst_2`와 `istore_1` 두 명령이 되었고, `a + b`는 `iload_1`, `iload_2`, `iadd` 세 명령이 되었다. 변수 이름 `a`, `b`, `sum`은 바이트코드 어디에도 없고 슬롯 번호 1, 2, 3만 남았다. 기본 옵션의 `javac`는 지역 변수 이름을 class 파일에 넣지 않기 때문이다. `System.out.println(sum)` 한 줄은 "출력 대상 객체를 올린다(`getstatic`), 인자를 올린다(`iload_3`), 메서드를 호출한다(`invokevirtual`)"의 세 단계가 되었다. 메서드 호출은 항상 대상과 인자를 스택에 먼저 쌓은 뒤 호출 명령이 그것들을 꺼내 가는 모양이다.

`javap -c` 출력에는 소스에 쓰지 않은 `public Main()`도 보인다.

```text
  public Main();
    Code:
       0: aload_0
       1: invokespecial #1                  // Method java/lang/Object."<init>":()V
       4: return
```

생성자를 하나도 선언하지 않은 클래스에는 매개변수 없는 기본 생성자가 암묵적으로 선언된다는 것이 명세상 보장(JLS 8.8.9)이고, `javac`는 그것을 이렇게 바이트코드로 만든다. 생성자는 J06에서 다룬다.

{{example:J01-L02-X02}}

출력은 소스에 적은 네 값 그대로다. 같은 `int` 대입인데도 `javap -c`로 보면 값의 크기에 따라 `javac`가 고른 명령이 다르다(발췌).

```text
       0: iconst_5
       1: istore_1
       2: bipush        100
       4: istore_2
       5: sipush        1000
       8: istore_3
       9: ldc           #7                  // int 100000
      11: istore        4
```

- `iconst_5`: -1부터 5까지는 값이 명령 자체에 들어 있는 전용 명령(`iconst_m1` ~ `iconst_5`)이 있다. 1바이트다.
- `bipush 100`: -128~127은 1바이트 피연산자에 값을 담는다. 2바이트다.
- `sipush 1000`: -32768~32767은 2바이트 피연산자에 담는다. 3바이트다.
- `ldc #7`: 그보다 큰 값은 명령에 담지 못하므로 상수 풀에 `Integer 100000` 항목을 만들고 번호로 불러온다. `javap -v`의 상수 풀에서 `#7 = Integer 100000`을 확인할 수 있다.
- `istore 4`: 짧은 형태는 `istore_0`부터 `istore_3`까지만 있다. 4번 슬롯부터는 슬롯 번호를 피연산자로 적는 일반 형태를 쓴다. 출력하는 쪽에서도 `iload 4`가 쓰인다.

각 명령의 범위와 의미는 JVMS가 정한 명세다. 그러나 "100이면 `bipush`를 쓴다"는 선택은 `javac`가 가장 짧은 명령을 고르도록 구현되어 있기 때문이다. 명세는 이 선택을 강제하지 않는다. 어느 명령을 쓰든 실행 결과는 같으므로 출력만 보고는 구별할 수 없다.

## 오류 예제

{{example:J01-L02-X03}}

이 예제는 `Main.java`와 `Greeter.java` 두 파일로 되어 있다. 플랫폼의 컴파일러 출력은 다음과 같다.

```text
src/Greeter.java:4: error: class Greeting is public, should be declared in a file named Greeting.java
public class Greeting {
       ^
1 error
```

메시지의 첫머리 `src/Greeter.java:4`가 문제의 파일과 줄을 가리킨다. `Main.java`에는 아무 문제가 없지만 두 파일을 한 번에 컴파일하므로 전체가 실패했고, 그래서 `Main`의 출력문도 실행되지 않았다. 고치는 방법은 둘이다. 클래스 이름을 `Greeter`로 되돌리거나, 파일 이름을 `Greeting.java`로 바꾼다. 어느 쪽이 맞는지는 다른 코드가 이 클래스를 어떤 이름으로 부르는지에 달려 있다. 이 오류는 이름과 파일의 대응을 검사하는 것이므로 구문 분석을 통과한 뒤, 클래스 선언을 처리할 때 보고된다. 실제로 `Main.java`에 `public class Hello`와 세미콜론 누락을 함께 넣어 플랫폼에서 실행하면 `';' expected` 하나만 보고되고 클래스 이름 오류는 나오지 않는다. 구문 오류를 고친 뒤에야 이름 오류가 나타난다.

{{example:J01-L02-X04}}

이 소스에는 7번 줄의 타입 오류(문자열을 `int` 변수에 대입)와 8번 줄의 구문 오류(세미콜론 누락)가 함께 있다. 그런데 플랫폼의 출력에는 오류가 하나뿐이다.

```text
src/Main.java:8: error: ';' expected
        System.out.println(count)
                                 ^
1 error
```

7번 줄이 8번 줄보다 앞에 있는데도 보고된 것은 8번 줄의 구문 오류다. 소스의 위치 순서가 아니라 **처리 단계의 순서**가 보고 순서를 정한다는 증거다. `javac`는 구문 분석 단계에서 세미콜론 누락을 발견했고, 구문 오류가 있으므로 이름과 타입 검사 단계로 넘어가지 않았다. 7번 줄은 구문으로는 올바르므로 구문 분석 단계에서는 문제가 없었다. `^`가 닫는 괄호 바로 뒤를 가리키는 것도 눈여겨본다. `javac`는 "여기에 `;`가 와야 하는데 다른 것이 왔다"는 지점, 즉 문장이 끝나야 할 자리를 가리킨다.

{{example:J01-L02-X05}}

X04에서 세미콜론만 고친 소스다. 이번에는 구문 분석을 통과했으므로 이름과 타입 검사가 실행되었고, 숨어 있던 오류가 나타났다.

```text
src/Main.java:5: error: incompatible types: String cannot be converted to int
        int count = "three";
                    ^
1 error
```

`incompatible types: String cannot be converted to int`는 "오른쪽 식의 타입은 `String`인데 왼쪽 변수의 타입 `int`로 바꿀 방법이 없다"는 뜻이다. 실무에서 오류 하나를 고쳤더니 새 오류가 나타나는 일은 흔하다. 대부분은 고친 것이 잘못되어서가 아니라 앞 단계가 통과되어 뒤 단계의 검사가 처음으로 실행되었기 때문이다. 오류 수가 줄지 않는다고 당황하지 말고, 메시지의 종류가 구문 오류에서 타입 오류로 바뀌었는지를 본다.

## 흔한 오해와 실패 원인

**오해 1. "javac는 첫 번째 오류에서 멈춘다."**
같은 단계 안에서는 여러 오류를 모아 보고한다. 세미콜론이 두 군데 빠지면 `2 errors`가 나온다. 멈추는 경계는 단계와 단계 사이다. 그래서 "보고된 오류를 다 고치면 끝"이 아니라 "이 단계의 오류를 다 고치면 다음 단계의 검사가 시작된다"가 정확하다.

**오해 2. "오류가 보고된 줄이 원인이 있는 줄이다."**
`javac`는 규칙이 깨졌다는 것을 **알아챈 위치**를 보고한다. 세미콜론 누락은 다음 토큰을 본 뒤에야 알 수 있고, 닫는 중괄호를 빠뜨리면 파일 끝에 도달해서야 짝이 모자란다는 것을 안다. 이때 플랫폼에는 파일의 마지막 줄 번호와 함께 `reached end of file while parsing`이 나온다. 원인은 그보다 위쪽 어딘가의 빠진 `}`다. 보고된 줄과 그 바로 위를 함께 본다.

**오해 3. "바이트코드는 소스를 한 줄씩 그대로 옮긴 것이고, 명세가 모양을 정한다."**
JVMS는 각 명령이 무슨 일을 하는지 정할 뿐, 같은 소스에서 어떤 명령 나열을 만들어야 하는지는 정하지 않는다. `bipush`와 `sipush`의 선택, 상수 풀 번호, 소스 한 줄이 몇 개의 명령이 되는지는 `javac` 구현의 결정이다. 바이트코드를 읽어 얻는 결론은 "이 컴파일러가 이렇게 번역했다"이다.

**오해 4. "class 파일에 변수 이름이 들어 있다."**
기본 옵션으로 컴파일하면 지역 변수는 슬롯 번호로만 남는다. J04에서 `NullPointerException` 메시지에 변수 이름 대신 `"<local1>"`이 찍히는 이유가 이것이다. 이름이 필요하면 `javac -g`로 디버그 정보를 넣는다.

**오해 5. "public이 아니면 파일 이름은 상관없으니 한 파일에 클래스를 몰아 넣어도 된다."**
컴파일은 되지만 클래스마다 class 파일이 따로 생기고, 소스에서 클래스를 찾기 어려워진다. 다른 파일에서 그 클래스를 쓰기 시작하면 `javac`가 소스 파일을 이름으로 찾지 못하는 문제도 생길 수 있다. 클래스 하나에 파일 하나를 기본으로 삼는다.

**실패 원인 점검 순서.** 컴파일 오류가 나면 (1) 출력 맨 아래의 오류 개수를 보고, (2) 첫 번째 오류부터 파일 이름과 줄 번호, `error:` 뒤의 문구를 읽고, (3) 그것이 구문 오류(`expected`, `reached end of file`, `illegal start of`)인지 이름·타입 오류(`cannot find symbol`, `incompatible types`)인지 분류한다. 구문 오류가 있으면 그것부터 고친 뒤 다시 컴파일해서 새로 나타나는 오류를 본다.

## 실무 적용과 한계

바이트코드를 직접 작성할 일은 드물지만 읽을 일은 생긴다. "이 코드에서 객체가 몇 개 만들어지는가", "이 연산은 컴파일 시점에 계산되는가 실행 시점에 계산되는가" 같은 질문은 추측 대신 `javap -c`로 확인할 수 있다. 이 과정에서도 분기와 반복(J03), 문자열 연결(J04), 재정의된 메서드의 호출(J07)을 바이트코드로 확인하는 강의가 이어진다.

라이브러리 버전 문제를 진단할 때도 class 파일 지식이 쓰인다. 상수 풀이 다른 클래스의 메서드를 이름과 서술자로 기록한다는 것은, 컴파일할 때 본 라이브러리와 실행할 때 쓰는 라이브러리가 다르면 그 이름을 실행 중에 찾지 못할 수 있다는 뜻이다. 이때는 컴파일은 성공했는데 실행 중에 `NoSuchMethodError` 같은 링크 오류가 난다. 빌드 도구로 의존성 버전을 고정하는 이유 중 하나다.

오류 메시지를 읽는 습관은 IDE를 쓸 때도 그대로 필요하다. IDE는 입력하는 동안 컴파일러와 비슷한 검사를 미리 해서 빨간 밑줄로 보여 주지만, 빌드 서버와 이 플랫폼에서 최종 판정을 내리는 것은 `javac`이고 메시지 문구도 IDE와 다를 수 있다.

한계도 있다. `javap`가 보여 주는 것은 `javac`의 출력이지 실제로 CPU에서 실행되는 기계어가 아니다. HotSpot은 실행 중에 자주 쓰이는 코드를 JIT 컴파일러로 다시 최적화하므로, 바이트코드 명령 수가 적다고 더 빠르다는 결론을 내릴 수 없다. 또한 이 강의의 오류 보고 순서와 메시지 문구는 JDK 17의 `javac` 기준이며 다른 버전이나 다른 컴파일러에서는 달라질 수 있다. 판단의 근거로 삼아도 되는 것은 "구문, 이름, 타입 규칙을 어긴 프로그램은 컴파일 오류다"라는 명세의 내용이다.

## 자기 설명 확인 문제

**Q1.** J01-L02-X04에서 7번 줄의 타입 오류가 소스에서 더 앞에 있는데도 8번 줄의 구문 오류만 보고된 이유는 무엇인가? 세미콜론을 고친 뒤 새 오류가 나타난 것은 수정이 잘못되었다는 뜻인가?

<details><summary>모범 설명 보기</summary>

`javac`는 소스 전체를 먼저 구문 분석하고, 구문 오류가 없을 때만 이름과 타입 검사 단계로 넘어간다. 7번 줄 `int count = "three";`는 문장 구조로는 올바르므로 구문 분석에서 걸리지 않는다. 8번 줄의 세미콜론 누락은 구문 오류이므로 구문 분석 단계에서 보고되었고, 그 때문에 타입 검사는 실행되지 않았다. 보고 순서를 정하는 것은 줄의 위치가 아니라 처리 단계의 순서다. 세미콜론을 고친 뒤 타입 오류가 나타난 것은 수정이 잘못되어서가 아니라, 구문 분석을 통과해 타입 검사가 처음으로 실행되었기 때문이다.

</details>

**Q2.** `iload_1`을 실행한 뒤에도 1번 슬롯의 값은 그대로인데, `istore_1`을 실행하면 피연산자 스택의 값이 사라진다. 두 명령의 차이를 데이터가 어디서 어디로 움직이는지로 설명하라.

<details><summary>모범 설명 보기</summary>

`iload_1`은 1번 지역 변수 슬롯의 값을 읽어 그 복사본을 피연산자 스택에 올린다. 슬롯에서 값을 가져가는 것이 아니므로 슬롯은 그대로다. `istore_1`은 피연산자 스택 맨 위의 값을 꺼내(pop) 1번 슬롯에 쓴다. 꺼냈으므로 스택에서는 그 값이 없어지고 스택 깊이가 하나 줄어든다. 로드는 지역 변수에서 스택으로의 복사, 스토어는 스택에서 지역 변수로의 이동이다.

</details>

**Q3.** `System.out.println(sum)`이 `getstatic`, `iload_3`, `invokevirtual` 세 명령이 되는 이유를 설명하라. 왜 `getstatic`이 가장 먼저 와야 하는가?

<details><summary>모범 설명 보기</summary>

JVM에서 메서드를 호출하려면 호출 대상 객체와 인자를 피연산자 스택에 먼저 쌓아 두어야 하고, 호출 명령이 그것들을 꺼내 간다. `println`의 대상은 정적 필드 `System.out`이 가리키는 `PrintStream` 객체이므로 `getstatic`으로 그 참조를 먼저 올린다. 그 위에 인자 `sum`의 값을 `iload_3`으로 올린다. 마지막으로 `invokevirtual #13`이 인자와 대상을 꺼내 상수 풀 #13이 가리키는 `println(int)`를 호출한다. 대상이 인자보다 스택 아래에 있어야 하므로 `getstatic`이 먼저 온다.

</details>

**Q4.** 소스에는 `a`, `b`, `sum`이라는 이름이 있는데 `javap -c` 출력에는 1, 2, 3이라는 번호만 있다. 반면 `System`, `out`, `println`은 상수 풀에 이름 그대로 남아 있다. 이 차이가 생기는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

지역 변수는 그 메서드의 프레임 안에서만 쓰이므로 JVM은 슬롯 번호만 알면 실행할 수 있다. 그래서 기본 옵션의 `javac`는 이름 정보(`LocalVariableTable`)를 넣지 않고 슬롯 번호로만 번역한다. 반면 `System.out`과 `println`은 다른 클래스에 정의된 것이고, 그 클래스는 실행할 때 따로 적재된다. 컴파일 시점에는 그것들의 메모리 위치를 알 수 없으므로 클래스 이름, 멤버 이름, 서술자를 상수 풀에 기호 참조로 적어 두고, JVM이 실행 중에 그 이름으로 실제 대상을 찾는다.

</details>

**Q5.** 플랫폼에서 `Main.java` 안의 클래스를 `public class Hello`로 바꾸면 컴파일 오류가 난다. 메시지는 파일 이름을 `Hello.java`로 바꾸라고 제안하는데, 이 플랫폼에서는 왜 클래스 이름을 `Main`으로 되돌리는 것이 맞는 수정인가? 이 규칙의 근거가 명세의 어느 쪽에 있는지도 함께 설명하라.

<details><summary>모범 설명 보기</summary>

`javac`는 public 최상위 클래스가 같은 이름의 파일에 있어야 한다는 제한을 강제하므로, 파일과 클래스 이름 중 하나를 다른 쪽에 맞추면 된다. 메시지는 일반적인 경우를 가정해 파일 이름 변경을 제안할 뿐이다. 이 플랫폼은 진입점 파일 이름을 `Main.java`로 고정하고 `Main` 클래스의 `main`을 실행하므로, 파일 이름을 바꾸는 선택지는 없고 클래스 이름을 `Main`으로 맞춰야 한다. 이 제한은 JLS 7.6이 파일 시스템에 소스를 저장하는 호스트 시스템에게 "강제할 수 있다"고 허용한 것이고, `javac`가 그 허용을 실제로 강제하는 구현이다.

</details>

## 관련 실습

- [J01-E03 컴파일되지 않는 첫 프로그램 수정](exercise:J01-E03): 여러 결함 때문에 컴파일되지 않는 프로그램을 javac 메시지의 줄 번호와 설명을 근거로 고쳐 기대 출력을 만든다. 어떤 결함이 들어 있는지는 미리 알려 주지 않으므로 메시지에서 직접 찾아야 한다.

이 문제는 오류가 여러 단계에 걸쳐 있으므로 한 번에 모든 오류가 보이지 않는다. 이 강의의 "실패 원인 점검 순서"대로 첫 오류를 분류하고, 하나를 고칠 때마다 다시 실행해 새로 나타나는 메시지를 읽는다. 고치기 전에 "이 오류는 어느 단계에서 보고되었는가"를 먼저 말로 적어 보면 수정 방향을 잘못 잡는 일이 줄어든다. 이어서 [클래스 로딩과 프로그램 실행](lesson:J01-L03)에서 class 파일이 JVM에 적재되어 실행되는 과정을 본다.

## 참고 자료

- [The Java Language Specification, Java SE 17, Chapter 7](https://docs.oracle.com/javase/specs/jls/se17/html/jls-7.html): 7.3절 컴파일 단위, 7.6절 최상위 클래스 선언과 파일 이름 제한.
- [The Java Virtual Machine Specification, Java SE 17, Chapter 2](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-2.html): 2.6절 프레임, 지역 변수, 피연산자 스택.
- [The Java Virtual Machine Specification, Java SE 17, Chapter 4](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-4.html): class 파일 형식, 상수 풀, `Code` 속성, `LineNumberTable`.
- [The Java Virtual Machine Specification, Java SE 17, Chapter 6](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-6.html): `iconst`, `bipush`, `sipush`, `ldc`, `iload`, `istore`, `iadd`, `getstatic`, `invokevirtual` 각 명령의 정의.
- [JDK 17 Tool Specifications: javac](https://docs.oracle.com/en/java/javase/17/docs/specs/man/javac.html): `-d`, `-g`, `-encoding` 옵션.
- [JDK 17 Tool Specifications: javap](https://docs.oracle.com/en/java/javase/17/docs/specs/man/javap.html): `-c`, `-v`, `-l`, `-p` 옵션.
