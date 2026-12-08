---
id: J01-L03
unit: J01
title: 클래스 로딩과 프로그램 실행
order: 3
summary: java 명령이 JVM을 시작해 진입 클래스를 로딩·링크·초기화하고 main을 호출하기까지의 순서, 클래스 로더의 위임 구조와 지연 로딩, 바이트코드 검증, main 시그니처, 패키지와 디렉터리 구조, 클래스패스와 단일 파일 실행, 인터프리터와 JIT 컴파일 개요를 다룬다.
objectives:
  - java 명령이 JVM 시작, 진입 클래스 로딩, 링크(검증·준비·해석), 초기화, main 호출을 거치는 순서를 도식으로 설명한다
  - 클래스가 처음 사용될 때 초기화된다는 규칙을 근거로 static 초기화 블록의 출력 순서를 예측한다
  - public static void main(String[] args)의 각 요소가 필요한 이유와 어긋났을 때의 실행기 메시지를 설명한다
  - 패키지 선언과 디렉터리 구조를 맞추고 정규화된 이름과 클래스패스로 여러 파일 프로그램을 컴파일·실행한다
  - import가 이름을 줄이는 컴파일 시점 기능일 뿐 클래스 로딩과 무관함을 실행 결과로 설명한다
  - 명세가 정한 동작(초기화 시점, 링크 오류 보고 위치)과 HotSpot 구현 세부사항(지연 로딩, JIT 컴파일)을 구분한다
prerequisites: [J01-L02]
estimated_minutes: 55
related_exercises: [J01-E04]
examples: [J01-L03-X01, J01-L03-X02, J01-L03-X03, J01-L03-X04, J01-L03-X05]
references:
  - {title: "The Java Language Specification, Java SE 17, Chapter 12. Execution", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-12.html"}
  - {title: "The Java Language Specification, Java SE 17, Chapter 7. Packages and Modules", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-7.html"}
  - {title: "The Java Virtual Machine Specification, Java SE 17, Chapter 5. Loading, Linking, and Initializing", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-5.html"}
  - {title: "The Java Virtual Machine Specification, Java SE 17, Chapter 4. The class File Format (4.10 Verification of class Files)", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-4.html"}
  - {title: "Java SE 17 Tools: The java Command", url: "https://docs.oracle.com/en/java/javase/17/docs/specs/man/java.html"}
  - {title: "Java SE 17 API: java.lang.ClassLoader", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/ClassLoader.html"}
  - {title: "JEP 330: Launch Single-File Source-Code Programs", url: "https://openjdk.org/jeps/330"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `java` 명령 한 줄이 실행되는 동안 JVM 안에서 일어나는 일을 "JVM 시작 → 진입 클래스 로딩 → 링크 → 초기화 → `main` 호출" 순서로 그리고 설명한다.
- 클래스가 처음 필요해지는 순간에 초기화된다는 규칙으로 여러 클래스에 흩어진 출력의 순서를 예측한다.
- `public static void main(String[] args)`에서 단어 하나가 빠지거나 바뀌면 왜 실행이 거부되는지 말한다.
- 패키지 선언, 디렉터리 구조, 정규화된 이름, 클래스패스의 관계를 맞추어 두 파일 이상의 프로그램을 실행한다.
- `import`가 하는 일과 하지 않는 일을 구분한다.
- 언어 명세가 보장하는 것과 HotSpot이라는 특정 구현이 그렇게 할 뿐인 것을 문장에서 구분한다.

## 선수 지식

- [javac와 바이트코드](lesson:J01-L02): `javac`가 소스를 클래스마다 하나의 `.class` 파일로 바꾸고, 그 안에 스택 기반 바이트코드와 다른 클래스·메서드를 이름으로 가리키는 기호 참조가 들어 있다는 점. 이 강의는 그 `.class` 파일이 실행 시점에 어떻게 쓰이는지를 다룬다.
- [Java 플랫폼과 JDK의 구성](lesson:J01-L01): JVM은 명세이고 HotSpot은 그 구현 중 하나라는 구분.

아직 배우지 않은 문법을 예제에서 다음과 같이 사용한다. 모두 여기서는 주어진 형태를 그대로 사용한다.

- `static { ... }` 블록(정적 초기화 블록): 클래스가 초기화될 때 한 번 실행되는 코드 묶음이다. 정식 설명은 J06에서 한다.
- `public static int limit() { return 3; }`처럼 다른 클래스에 정의한 static 메서드: 메서드 선언은 J05에서 정식으로 다룬다. 이 강의에서는 "다른 클래스에 있는 이름 붙은 코드 묶음을 `클래스이름.메서드이름(...)`으로 호출한다"는 것만 쓴다.
- `int first = ...;` 같은 변수 선언(J02), `"문자열" + 값` 형태의 출력 연결(J02, J04), `args.length`(배열의 길이, J04).

## 개념과 배경

### 정의

`java` 명령은 `.class` 파일을 "실행"하는 것처럼 보이지만, 실제로는 JVM이라는 프로그램을 띄운 뒤 그 JVM에게 "이 이름의 클래스에서 `main`을 시작하라"고 지시하는 것이다. JVM은 그 지시를 수행하려고 클래스마다 다음 세 단계를 거친다. 용어는 JLS 12장과 JVMS 5장을 따른다.

- **로딩(loading)**: 클래스의 이름으로 그 클래스의 바이너리 표현(보통 `.class` 파일의 바이트)을 찾아 JVM 내부의 클래스로 만드는 일. 찾고 읽는 역할은 **클래스 로더**가 맡는다.
- **링크(linking)**: 로딩한 클래스를 실행 가능한 상태로 JVM에 결합하는 일. 세 하위 단계로 나뉜다.
  - **검증(verification)**: 바이트코드가 형식과 타입 규칙을 지키는지 검사한다.
  - **준비(preparation)**: static 필드의 저장 공간을 만들고 기본값(0, `false`, `null`)으로 채운다. 이 단계에서는 프로그래머가 쓴 초기화 코드를 실행하지 않는다.
  - **해석(resolution)**: `.class` 안의 기호 참조(예: "`text.Label` 클래스의 `box` 메서드")를 실제 메모리 위의 대상과 연결한다.
- **초기화(initialization)**: 프로그래머가 쓴 static 필드 초기화 식과 `static` 블록을 소스에 적힌 순서대로 실행한다.

### 존재 이유

C 같은 언어는 빌드 마지막에 링커가 모든 목적 파일을 하나의 실행 파일로 묶는다. 실행 파일을 만드는 순간 "필요한 함수가 다 있는가"가 확정된다. Java는 이 일을 미룬다. `javac`는 클래스마다 따로 `.class` 파일을 만들 뿐 프로그램 전체를 하나로 묶지 않고, 어떤 클래스가 어떤 클래스를 쓰는지는 이름(기호 참조)으로만 기록한다. 실제 연결은 실행 중에 JVM이 한다.

이렇게 미루면 얻는 것이 있다. 실행에 실제로 쓰이는 클래스만 읽으면 되고, 라이브러리 jar 하나만 새 버전으로 바꿔 끼울 수 있고, 프로그램이 실행 중에 클래스를 추가로 불러오는 플러그인 구조도 가능하다. 대가도 있다. 컴파일할 때는 있던 클래스가 실행할 때 없을 수 있고, 메서드 이름이 바뀐 새 버전이 섞여 들어올 수도 있다. 이런 문제는 실행 중에 `NoClassDefFoundError`, `NoSuchMethodError` 같은 오류로 드러난다. 또 `.class` 파일은 `javac`가 아닌 다른 도구가 만들었거나 전송 중에 손상되었을 수 있으므로, JVM은 받은 바이트코드를 그대로 믿지 않고 검증한다. 이 강의의 모든 규칙은 "연결을 실행 시점까지 미룬다"는 이 설계에서 나온다.

## 문법과 사용법

### main 메서드의 시그니처

JLS 12.1.4는 진입 메서드 `main`이 `public`, `static`, `void`이고 `String` 배열 형식의 매개변수 하나를 가져야 한다고 정한다. 각 요소가 필요한 이유와, 이 강의를 쓰며 JDK 17에서 각 요소를 일부러 틀리게 해 실행했을 때 `java` 실행기가 낸 메시지는 다음과 같다. 네 경우 모두 `javac`는 오류 없이 컴파일한다. 문법적으로는 평범한 메서드이기 때문이다.

| 요소 | 필요한 이유 | 어긋났을 때 실행기 메시지(첫 줄) |
|---|---|---|
| `public` | 실행기는 클래스 바깥에서 `main`을 호출한다. 바깥에서 부를 수 있는 접근 수준이어야 한다 | `Error: Main method not found in class Main, ...` |
| `static` | 실행 시작 시점에는 `Main` 객체가 하나도 없다. 객체 없이 클래스 이름만으로 부를 수 있어야 한다 | `Error: Main method is not static in class Main, ...` |
| `void` | 실행기는 반환값을 쓰지 않는다. 프로세스의 종료 코드는 반환값이 아니라 끝난 방식으로 정해진다(정상 종료는 0, 잡히지 않은 예외로 끝나면 0이 아닌 값) | `Error: Main method must return a value of type void in class Main, ...` |
| `String[] args` | 명령행 인자를 문자열 배열로 넘겨받는 자리다. 매개변수 모양이 다르면 같은 이름의 다른 메서드로 취급된다 | `Error: Main method not found in class Main, ...` |

매개변수 이름 `args`는 관례일 뿐이어서 다른 이름도 된다. `String... args`(가변 인자 형태)도 같은 배열 매개변수로 취급되어 정상 실행된다. 메시지의 문구는 명세가 아니라 JDK 실행기의 구현이 정한 것이므로 버전에 따라 다를 수 있다. 이 플랫폼은 인자 없이 프로그램을 실행하므로 `args`는 길이 0인 배열이다.

### 패키지 선언과 디렉터리 구조

패키지는 클래스 이름의 이름공간이다. 소스 파일 맨 위의 `package app;`은 "이 파일의 클래스는 `app` 패키지에 속한다"는 선언이고, 그때 클래스의 **정규화된 이름(fully qualified name)**은 `app.Main`이 된다. 패키지 선언이 없는 파일의 클래스는 이름 없는 패키지(기본 패키지)에 속하고 정규화된 이름은 그냥 `Main`이다.

다음은 두 패키지로 나뉜 프로그램이다. 아래 트리, 명령, 출력은 이 강의를 쓰며 호스트의 JDK 17에서 실제로 실행해 확인한 것이다.

```text
src/
  app/Main.java       package app;  import text.Label;  ...  Label.box("app.Main 실행")
  text/Label.java     package text; public class Label { public static String box(String s) ... }
```

```text
$ javac -encoding UTF-8 -d out src/app/Main.java src/text/Label.java
$ find out -type f
out/app/Main.class
out/text/Label.class
$ java -cp out app.Main
[app.Main 실행]
```

`javac -d out`은 클래스 파일을 `out` 아래에 두되, **패키지 선언을 보고** 하위 디렉터리를 만든다. `app.Main`은 `out/app/Main.class`로, `text.Label`은 `out/text/Label.class`로 간다. 실행할 때는 파일 경로가 아니라 정규화된 이름 `app.Main`을 준다. 이 플랫폼도 문제의 진입점이 `app/Main.java`에 있으면 `java -cp out/main app.Main` 형태로 실행한다.

규칙을 정리하면 다음과 같다.

- 클래스 파일은 반드시 "클래스패스 항목 + 패키지 경로 + 클래스이름.class" 위치에 있어야 JVM이 찾는다. 이것이 탐색 규칙이다.
- 소스 파일을 패키지와 같은 디렉터리에 두는 것은 관례다. `javac`에 파일을 직접 나열하면 위치가 달라도 컴파일은 된다. 그러나 빌드 도구, IDE, 이 플랫폼의 채점기는 모두 이 관례를 전제로 동작하므로 반드시 맞춘다.
- 기본 패키지의 클래스는 이름 있는 패키지의 클래스에서 쓸 수 없다. `app.Main`에서 기본 패키지의 `Helper`를 부르면 `cannot find symbol`로 컴파일되지 않는다(호스트 JDK 17로 확인). 그래서 여러 패키지로 나눈 프로그램은 진입점도 패키지에 넣는 것이 보통이다.

### 클래스패스

**클래스패스(class path)**는 JVM의 애플리케이션 클래스 로더가 클래스를 찾을 때 출발점으로 삼는 디렉터리와 jar 파일의 목록이다. `-cp`(`-classpath`, `--class-path`와 같다)로 지정한다. 지정하지 않고 환경 변수 `CLASSPATH`도 없으면 현재 디렉터리(`.`)가 클래스패스다. 여러 항목은 Windows에서는 `;`, Linux와 macOS에서는 `:`로 잇는다. 플랫폼의 채점 환경은 Linux이므로 `out/main:junit.jar`처럼 쓴다.

`app.Main`을 찾을 때 JVM은 클래스패스의 각 항목 아래에서 `app/Main.class`를 찾는다. 같은 클래스 파일이 있어도 출발점과 이름이 어긋나면 찾지 못한다. 위의 `out` 디렉터리로 호스트에서 실행해 본 결과는 다음과 같다.

```text
$ java -cp out Main
Error: Could not find or load main class Main
Caused by: java.lang.ClassNotFoundException: Main

$ cd out/app
$ java Main
Error: Could not find or load main class Main
Caused by: java.lang.NoClassDefFoundError: Main (wrong name: app/Main)
```

첫 번째는 `out/Main.class`라는 파일이 없어서 실패한다. 두 번째는 클래스패스가 `out/app`이므로 `Main.class` 파일은 찾았지만, 파일을 열어 보니 그 안의 클래스 이름이 `app/Main`이어서 요청한 `Main`과 다르다(`wrong name`). 파일을 찾는 일과 그 파일이 요청한 클래스인지 확인하는 일이 따로 있다는 것을 보여 준다.

### import

```java
import text.Label;        // 이 파일 안에서 text.Label을 Label로 줄여 쓴다
import text.*;            // text 패키지의 공개 클래스 전체를 짧은 이름으로 (하위 패키지는 제외)
```

`import`는 컴파일러에게 "이 파일에서 짧은 이름 `Label`은 `text.Label`을 뜻한다"고 알려 주는 선언이다(JLS 7.5). 클래스 파일에는 정규화된 이름이 기록되므로, 컴파일이 끝나면 `import`는 흔적이 남지 않는다. 그래서 `import`는 클래스를 불러오지도, 초기화하지도 않는다. 정규화된 이름 `text.Label.box(...)`로 쓰면 `import` 없이도 같은 클래스를 쓸 수 있다. `java.lang` 패키지(`String`, `System` 등)와 같은 패키지의 클래스는 `import` 없이 짧은 이름으로 쓴다.

### 소스 파일 하나를 바로 실행하기

JDK 11부터 `java Hello.java`처럼 소스 파일을 직접 줄 수 있다(JEP 330, 단일 파일 소스 코드 실행). 실행기가 파일을 메모리에서 컴파일한 뒤 파일의 **첫 번째 최상위 클래스**의 `main`을 실행한다. 디스크에 `.class` 파일은 남지 않는다. 호스트 JDK 17에서 확인한 동작은 다음과 같다.

```text
$ java Hello.java a b
소스 파일을 바로 실행했다
인자 개수: 2
$ ls
Hello.java
```

한계도 분명하다. JDK 17의 이 방식은 **주어진 소스 파일 하나만** 컴파일한다. 같은 디렉터리에 `text/Label.java`가 있어도 함께 컴파일하지 않으므로, 그 클래스를 쓰는 `Main.java`를 이 방식으로 실행하면 다음처럼 실패한다.

```text
$ java Main.java
Main.java:1: error: package text does not exist
import text.Label;
           ^
Main.java:5: error: cannot find symbol
        System.out.println(Label.box("두 파일"));
                           ^
  symbol:   variable Label
  location: class Main
2 errors
error: compilation failed
```

이미 컴파일된 클래스가 클래스패스에 있으면 그것은 쓸 수 있다. 짧은 실험이나 스크립트에는 편리하지만, 여러 파일로 된 프로그램은 `javac`로 컴파일한 뒤 `java`로 실행한다.

## 동작 원리

### java 명령의 실행 순서

```mermaid
flowchart LR
  A["java -cp out app.Main"] --> B["JVM 시작"]
  B --> C["진입 클래스 로딩: 애플리케이션 클래스 로더가 out/app/Main.class를 찾음"]
  C --> D["링크: 검증, 준비, 해석(필요할 때)"]
  D --> E["실행기가 main 메서드 모양 확인"]
  E --> F["초기화: static 필드 초기화 식과 static 블록 실행"]
  F --> G["main(String[] args) 호출"]
  G --> H["실행 중 처음 쓰는 클래스마다 로딩, 링크, 초기화"]
  H --> G
```

JLS 12.1은 가상의 클래스 `Test`를 예로 들어 이 흐름을 로딩(12.1.1), 링크(12.1.2), 초기화(12.1.3), `main` 호출(12.1.4)로 설명한다. 그림의 "`main` 메서드 모양 확인" 단계는 JDK 실행기 구현의 동작이다. static이 빠진 `main`을 가진 클래스에 `static` 블록을 넣고 실행해 보면 `static` 블록의 출력 없이 `Main method is not static` 메시지만 나온다(호스트 JDK 17로 확인). 실행기가 초기화 전에 `main`을 확인한다는 뜻이다.

`main`이 시작된 뒤에도 로딩은 끝나지 않는다. `main` 안의 코드가 다른 클래스를 처음 쓰는 순간마다 그 클래스에 대해 같은 단계가 일어난다. 그림의 마지막 화살표가 이것을 나타낸다.

### 로딩과 클래스 로더

클래스 로더는 "이름을 받아 클래스를 돌려주는" 객체다. JDK 9 이후의 JDK에는 세 가지 내장 클래스 로더가 있다.

| 로더 | 맡는 클래스 | 예 |
|---|---|---|
| 부트스트랩 로더 | JDK의 핵심 모듈 | `java.lang.String`, `java.lang.System` |
| 플랫폼 로더 | 그 밖의 일부 JDK 모듈 | `java.sql.Date` |
| 애플리케이션(시스템) 로더 | 클래스패스의 클래스 | 우리가 만든 `Main`, `text.Label` |

로더들은 부모-자식 관계를 이루고, 기본 동작은 **위임(delegation)**이다. 애플리케이션 로더가 어떤 이름을 요청받으면 먼저 부모 쪽에 맡겨 보고, 부모 쪽이 그 클래스를 맡지 않을 때 자신의 클래스패스에서 찾는다.

```mermaid
flowchart LR
  REQ["요청: text.Label"] --> APP["애플리케이션 로더"]
  APP -->|"1. 먼저 부모 쪽에 위임"| PLAT["플랫폼 로더"]
  PLAT -->|"위임"| BOOT["부트스트랩 로더"]
  BOOT -.->|"JDK 핵심 클래스가 아님"| PLAT
  PLAT -.->|"JDK 클래스가 아님"| APP
  APP -->|"2. 직접 탐색"| CP["클래스패스: out/text/Label.class"]
```

이 구조의 효과는 클래스패스에 같은 이름의 클래스를 넣어도 JDK의 핵심 클래스를 가로챌 수 없다는 것이다. `java.lang.String`은 언제나 부트스트랩 로더가 정의한 것이 쓰인다. JDK 9부터 내장 로더는 패키지가 어느 모듈에 속하는지 보고 해당 로더에 바로 맡기는 방식으로 구현되어 있지만, 이 효과는 같다. 각 로더가 실제로 무엇을 맡는지는 실행 예제 X03에서 확인한다.

### 링크: 검증, 준비, 해석

**검증**은 바이트코드를 실행하기 전에 "이 코드가 JVM을 망가뜨릴 수 없다"는 것을 정적으로 확인하는 단계다(JVMS 4.10). 예를 들어 피연산자 스택에 `int`가 있는데 참조를 기대하는 명령이 오지 않는지, 스택이 넘치거나 비지 않는지, 점프 명령이 명령 중간으로 뛰지 않는지, 초기화되지 않은 지역 변수를 읽지 않는지를 검사한다. `javac`가 만든 코드는 이 규칙을 지키지만 JVM은 `.class` 파일을 누가 만들었는지 알 수 없다. 손으로 조작한 파일이나 손상된 파일이 메모리를 임의로 해석하게 두면 Java의 타입 안전성이 무너지므로 검증이 필요하다. 검증에 실패하면 `VerifyError`가 발생한다.

HotSpot 구현 세부사항으로, 기본 설정에서는 애플리케이션 클래스는 검증하고 부트스트랩 로더가 읽는 JDK 핵심 클래스는 검증을 생략한다. 검증을 끄는 `-Xverify:none` 옵션은 JDK 13에서 사용 중단(deprecated)되었고 JDK 17에서 쓰면 경고가 출력된다.

**준비**는 static 필드의 자리를 만들고 기본값으로 채운다. **해석**은 기호 참조를 실제 대상으로 바꾼다. JLS 12.3은 해석을 언제 할지 구현에 맡긴다. 클래스를 링크할 때 모든 참조를 미리 해석해도 되고, 각 참조를 처음 실행할 때 해석해도 된다. 대신 명세는 한 가지를 요구한다. 링크 중 발견한 오류는 **프로그램이 그 클래스를 실제로 필요로 하는 지점에서** 던져야 한다. 그래서 어느 구현에서든 다음 실험의 결과는 같다. `Main`과 `text.Label`을 함께 컴파일한 뒤 `Label`의 `box` 메서드 이름을 `frame`으로 바꾸고 `Label.java`만 다시 컴파일했다. 그리고 `Main`을 실행했다(호스트 JDK 17).

```text
main 시작
Exception in thread "main" java.lang.NoSuchMethodError: 'java.lang.String text.Label.box(java.lang.String)'
	at Main.main(Main.java:6)
```

`Main.class`에는 여전히 "`text.Label`의 `box(String)`"라는 기호 참조가 있지만 새 `Label.class`에는 그런 메서드가 없다. 오류는 `main` 시작 시점이 아니라 그 참조를 처음 쓰는 6번째 줄에서 났다. `Label.class`를 아예 지우고 실행하면 같은 자리에서 `java.lang.NoClassDefFoundError: text/Label`이 나고, 그 원인으로 `ClassNotFoundException: text.Label`이 함께 출력된다. 컴파일할 때는 멀쩡했던 프로그램이 실행할 때 깨질 수 있다는 것이 "연결을 미룬다"는 설계의 대가다.

### 초기화: 명세가 정한 시점

로딩과 해석의 시점은 구현에 여유가 있지만, **초기화 시점은 명세가 정확히 정한다**. JLS 12.4.1에 따르면 클래스 T는 다음 중 하나가 처음 일어나기 직전에 초기화된다.

- T의 인스턴스를 만든다.
- T에 선언된 static 메서드를 호출한다.
- T에 선언된 static 필드에 값을 대입한다.
- T에 선언된 static 필드를 읽는다. 단, 컴파일 시점 상수(`static final int MAX = 3;`처럼 상수 식으로 초기화한 `final` 필드)는 제외한다.

이 밖에 하위 클래스가 초기화될 때 상위 클래스가 먼저 초기화되는 규칙 등이 있으며 J06 이후에 다룬다. 진입 클래스는 `main`을 호출하기 전에 초기화된다(JLS 12.1.3). 초기화는 클래스마다 한 번뿐이다. 이 규칙 덕분에 `static` 블록의 출력 순서는 어느 JVM에서나 같고, 실행 예제의 기대 출력으로 쓸 수 있다. 위 목록에 `import`나 변수의 타입으로 이름을 적는 일은 없다는 점도 기억해 둔다.

### 명세와 구현의 구분

| 질문 | 명세가 정한 것 | HotSpot(JDK 17)에서 관찰되는 것 |
|---|---|---|
| 언제 초기화하는가 | 처음 능동적으로 사용하기 직전 (JLS 12.4.1) | 명세대로 |
| 언제 로딩하는가 | 구현의 재량. 단 오류는 사용 지점에서 보고 | 처음 필요할 때 로딩한다(지연 로딩) |
| 언제 해석하는가 | 구현의 재량. 단 오류는 사용 지점에서 보고 | 참조를 처음 실행할 때 해석한다 |
| 어떻게 실행하는가 | 바이트코드의 의미만 정한다 | 인터프리터로 시작해 자주 쓰는 코드는 JIT 컴파일 |

HotSpot의 지연 로딩은 `-Xlog:class+load` 옵션으로 관찰할 수 있다. 실행 예제 X01을 호스트에서 이 옵션으로 실행하고 JDK 클래스 줄을 걸러 낸 결과는 다음과 같다(시각과 경로는 실행마다 다르다).

```text
[0.095s][info][class,load] Main source: file:/.../out/
1. Main 클래스 초기화
2. main 메서드 시작
3. 아직 Config를 사용하지 않았다
[0.098s][info][class,load] util.Config source: file:/.../out/
4. Config 클래스 초기화
5. 첫 호출 결과: 3
6. 두 번째 호출 결과: 3
```

`util.Config`는 프로그램 시작 시점이 아니라 3번 출력 뒤에 로딩되었다. 걸러 내기 전의 전체 로그를 보면 이 실행에서는 `Main`보다 먼저 JDK 클래스가 400개 넘게 로딩되었다(개수는 JDK 버전과 설정에 따라 다르다). `Hello, World` 한 줄을 출력하는 프로그램도 JVM 입장에서는 수백 개의 클래스를 준비하는 일이다.

### 인터프리터와 JIT 컴파일

JVM 명세는 바이트코드 명령 하나하나의 의미만 정하고, 그것을 어떻게 실행할지는 정하지 않는다. 아래는 HotSpot 구현 세부사항이다.

HotSpot은 처음에 바이트코드를 **인터프리터**로 실행한다. 명령을 하나씩 읽어 그 의미대로 동작하므로 시작은 빠르지만 같은 코드를 반복할 때 느리다. 실행하면서 메서드 호출 횟수와 반복 횟수를 세어, 자주 실행되는 메서드(핫스팟)를 **JIT(Just-In-Time) 컴파일러**로 그 CPU의 기계어로 번역해 두고 이후에는 기계어를 실행한다. JDK 17의 HotSpot은 빠르게 번역하는 C1과 오래 걸리지만 더 최적화하는 C2를 단계적으로 쓰는 계층형 컴파일을 기본으로 한다. `java -version` 출력의 `mixed mode`는 인터프리터와 JIT를 함께 쓴다는 뜻이고, `-Xint` 옵션을 주면 `interpreted mode`로 바뀌어 인터프리터만 쓴다.

이 때문에 같은 코드도 실행 초반보다 충분히 반복된 뒤에 더 빨라질 수 있다. 짧은 실행 한 번의 시간으로 코드의 성능을 판단하면 안 되는 이유다. 어떤 메서드가 언제 컴파일되는지는 실행마다 달라질 수 있으며 프로그램의 결과에는 영향을 주지 않는다. 바뀌는 것은 속도뿐이다.

## 실행 예제

{{example:J01-L03-X01}}

출력 번호가 곧 실행 순서다. 1번이 `main`보다 먼저 나온 것은 진입 클래스 `Main`이 `main` 호출 전에 초기화되기 때문이다(JLS 12.1.3). `import util.Config;`는 파일 맨 위에 있지만 2번과 3번이 출력될 때까지 `Config`의 `static` 블록은 실행되지 않았다. `Config.limit()`라는 static 메서드 호출이 처음 일어나기 직전에 초기화가 일어나 4번이 출력되고, 그다음에 메서드가 3을 돌려주어 5번이 출력된다. 두 번째 호출에서는 초기화가 반복되지 않으므로 4번이 다시 나오지 않는다. 이 순서는 명세가 정한 초기화 시점에서 나오므로 어느 JVM에서나 같다. 반면 `Config`가 "언제 로딩되었는가"는 이 출력만으로는 알 수 없다. 앞 절의 `-Xlog:class+load` 로그가 HotSpot에서는 로딩도 같은 시점에 일어난다는 것을 보여 주었다.

{{example:J01-L03-X02}}

첫 줄은 `import text.Label;` 덕분에 짧은 이름 `Label`로 호출했고, 둘째 줄은 정규화된 이름 `text.Label`로 같은 메서드를 호출했다. 두 줄의 결과가 같다는 것은 `import`가 이름을 줄이는 기능일 뿐임을 보여 준다. `import text.Spare;`도 있지만 `Spare`의 `static` 블록이 출력한다던 "Spare 클래스 초기화"는 어디에도 없다. `Spare`의 메서드를 호출하거나 필드를 쓰는 코드가 없으므로 초기화되지 않은 것이다. 이 예제를 호스트의 HotSpot에서 `-Xlog:class+load`로 실행해 보면 애플리케이션 클래스 중 `Main`과 `text.Label`만 로딩되고 `text.Spare`는 로딩조차 되지 않는다. 마지막 줄은 플랫폼이 명령행 인자 없이 실행하므로 `args`의 길이가 0임을 보여 준다.

{{example:J01-L03-X03}}

`Main`은 클래스패스에서 왔으므로 애플리케이션 로더가 정의했고, 그 로더의 이름은 `app`이다. 부모는 플랫폼 로더(`platform`)이고, `java.sql.Date`는 플랫폼 로더가 정의했다. `String`의 로더 자리에 `null`이 나온 것은 오류가 아니다. `Class.getClassLoader`의 API 문서는 구현이 부트스트랩 로더를 `null`로 나타낼 수 있다고 적고 있고, 이 JDK가 그렇게 한다. 부트스트랩 로더는 JVM 내부에 구현되어 있어 대응하는 Java 객체가 없기 때문이다. 어떤 JDK 모듈을 어느 로더가 맡는지는 JDK 구현이 정하는 사항이다. 이 출력은 이 플랫폼의 JDK 17에서 확인한 것이다.

## 오류 예제

{{example:J01-L03-X04}}

이 코드는 컴파일된다. `public void main(String[] args)`는 문법적으로 완전히 정상인 인스턴스 메서드이기 때문이다. 문제는 실행 시점에 드러난다. 플랫폼에서 실행한 결과는 다음과 같다.

```text
Error: Main method is not static in class Main, please define the main method as:
   public static void main(String[] args)
```

실행기는 `Main` 클래스를 로딩한 뒤 `main`이라는 이름의 메서드가 진입점의 모양을 갖췄는지 확인하고, static이 아니므로 거부했다. 실행 시작 시점에는 `Main` 객체가 없으므로 인스턴스 메서드를 부를 방법이 없다. 이 메시지는 예외의 스택 트레이스가 아니라 실행기가 직접 출력하는 안내문이고, 종료 코드는 1이다. 메시지가 알려 주는 대로 `static`을 넣으면 해결된다. 컴파일이 성공했다고 실행 준비가 끝난 것은 아니라는 점, 그리고 `main` 시그니처 검사는 `javac`가 아니라 `java` 쪽에서 한다는 점이 요점이다.

{{example:J01-L03-X05}}

플랫폼의 컴파일 오류 메시지는 다음과 같다.

```text
src/Main.java:5: error: cannot find symbol
        System.out.println(Label.box("import 없음"));
                           ^
  symbol:   variable Label
  location: class Main
1 error
```

`text/Label.java`는 함께 컴파일되었으므로 클래스는 존재한다. 그러나 이 파일에는 `import text.Label;`이 없어서 컴파일러는 짧은 이름 `Label`이 무엇인지 모른다. `Label.box(...)`의 점 앞자리는 문법상 변수, 클래스, 패키지 이름 중 무엇이든 될 수 있다. 컴파일러가 어느 것으로도 찾지 못해 `symbol: variable Label`로 보고한 것이다. "변수"라는 말에 끌려 변수 선언을 찾지 말고 "이 이름을 모른다"로 읽는다. 고치는 방법은 둘이다. `import text.Label;`을 추가하거나 `text.Label.box(...)`처럼 정규화된 이름으로 쓴다. X02와 함께 보면 `import`는 오직 컴파일 시점의 이름 문제라는 것이 드러난다.

### 패키지 선언과 디렉터리가 어긋날 때

플랫폼이 `app/Main.java`를 진입점으로 실행하는 문제에서 가장 흔한 실패는 패키지 선언과 디렉터리가 어긋나는 것이다. 다음은 `app/Main.java` 파일의 첫 줄을 `package application;`으로 잘못 쓴 소스 디렉터리를 플랫폼의 실행기로 실행한 실제 결과다(이 경우는 실행 예제로 만들 수 없어 설명용 블록으로 싣는다).

```text
src/
  app/Main.java      package application;  ← 디렉터리는 app인데 선언은 application
  text/Label.java    package text;
```

문제 화면에서 `실행`하면 결과 패널에 상태 `실행 오류`와 `종료 코드 1`이 표시되고, `표준 오류 (stderr)` 상자에 다음이 나온다.

```text
Error: Could not find or load main class app.Main
Caused by: java.lang.ClassNotFoundException: app.Main
```

`컴파일 오류` 상자가 없으므로 컴파일은 성공했고, 실패는 표준 오류에 나온 실행 단계 메시지다(결과 화면 읽는 법은 [플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)에서 다룬다).

컴파일은 성공한다. `javac -d`는 소스 위치가 아니라 선언을 따르므로 클래스 파일을 `out/main/application/Main.class`에 만든다. 플랫폼은 디렉터리를 보고 `app.Main`을 실행하려 하고, 클래스패스에서 `app/Main.class`를 찾지 못해 실패한다. 호스트에서 `javac -d` 없이 소스 옆에 클래스 파일을 만든 뒤 `java -cp src app.Main`으로 실행하면 `NoClassDefFoundError: app/Main (wrong name: application/Main)`이 나온다. 파일은 찾았지만 안에 든 이름이 다르다는 뜻이다. 두 메시지 모두 "선언한 패키지 + 클래스 이름"과 "실행에 쓴 정규화된 이름 + 디렉터리 위치"가 일치하는지부터 보라는 신호다.

## 흔한 오해와 실패 원인

**오해 1. "`java Main.class`처럼 파일을 실행한다."**
[앞 강의](lesson:J01-L01)에서 본 대로 `java`가 받는 것은 파일 경로가 아니라 클래스 이름이고, `java Main.class`는 `Main.class`라는 이름의 클래스를 찾다가 실패한다. 패키지에 든 클래스도 마찬가지다. 클래스 파일의 경로를 주는 것이 아니라 `java -cp out app.Main`처럼 시작점(클래스패스)과 정규화된 이름을 따로 준다. 파일 위치는 클래스패스와 패키지 경로로 결정된다.

**오해 2. "`import`하면 그 클래스가 메모리에 올라온다."**
`import`는 컴파일러에게 이름을 알려 줄 뿐 클래스 파일에 남지 않는다. X02에서 `import`한 `Spare`는 초기화되지 않았고, HotSpot 로그에서도 로딩되지 않았다. 반대로 `import` 없이 정규화된 이름으로 써도 사용 시점에 정상적으로 로딩된다.

**오해 3. "프로그램이 시작할 때 모든 클래스가 한꺼번에 준비된다."**
초기화는 명세상 처음 사용하기 직전에 일어나고, HotSpot은 로딩도 그때 한다. 그래서 실행 경로에 따라 어떤 클래스는 끝까지 로딩되지 않는다. 존재하지 않는 클래스를 참조하는 코드가 있어도 그 코드가 실행되지 않으면 오류가 나지 않을 수 있다.

**오해 4. "컴파일에 성공했으면 실행 중에 클래스나 메서드를 못 찾는 일은 없다."**
컴파일 시점과 실행 시점의 클래스패스가 다르거나 일부 클래스만 다시 컴파일하면 `NoClassDefFoundError`, `NoSuchMethodError`가 난다. "다른 컴퓨터에서는 되는데 여기서는 안 된다"는 문제의 상당수가 이것이다. 의심되면 모든 소스를 깨끗한 출력 디렉터리로 다시 컴파일한다.

**오해 5. "소스 디렉터리만 맞으면 패키지 선언은 없어도 된다."**
패키지를 정하는 것은 파일 위치가 아니라 `package` 선언이다. 선언이 없으면 파일이 `app` 디렉터리에 있어도 기본 패키지의 `Main`이 된다. 위치와 선언을 둘 다 맞춰야 한다.

**오해 6. "`main`의 시그니처가 틀리면 컴파일 오류가 난다."**
`static`이 빠지거나 반환 타입이 `int`인 `main`도 문법상 평범한 메서드라서 컴파일된다. 검사는 `java` 실행기가 한다. 그래서 오류 메시지가 컴파일 단계가 아니라 실행 단계에 나온다.

**오해 7. "JIT 컴파일이 있으니 Java는 처음부터 기계어로 실행된다."**
HotSpot은 인터프리터로 시작해 자주 실행되는 코드만 컴파일한다. 또 JIT는 HotSpot의 선택이지 JVM 명세의 요구가 아니다.

**실패 원인 점검 순서.** "클래스를 찾을 수 없다"는 메시지를 만나면 다음 순서로 확인한다. (1) 실행에 쓴 이름이 정규화된 이름인가. (2) 그 클래스 소스의 `package` 선언이 그 이름의 패키지 부분과 같은가. (3) 클래스 파일이 "클래스패스 항목/패키지 경로/클래스이름.class"에 실제로 있는가. (4) `-cp`가 패키지 경로의 시작점(예: `out`)을 가리키는가, 그 안쪽(예: `out/app`)을 가리키는가.

## 실무 적용과 한계

- 실무 빌드 도구(Gradle, Maven)는 `src/main/java/` 아래에 패키지 디렉터리를 두고, 컴파일 결과를 `build/classes` 같은 곳에 모은 뒤 의존 라이브러리 jar들과 함께 클래스패스를 구성한다. 이 강의의 `-d out`과 `-cp out`을 도구가 대신 해 주는 것이다. 도구가 만든 명령이 실패할 때 원인을 읽으려면 이 규칙을 알아야 한다.
- 운영 환경에서 흔한 장애 중 하나는 같은 라이브러리의 서로 다른 버전이 클래스패스에 함께 들어가 `NoSuchMethodError`가 나는 것이다. 메시지에 나온 클래스가 어느 jar에서 로딩되었는지 `-Xlog:class+load`(HotSpot)로 확인하면 원인이 좁혀진다.
- Spring 같은 프레임워크는 애플리케이션이 시작할 때 클래스패스를 탐색하고 클래스를 로딩한다. 시작 시간이 긴 이유 중 하나다. 반대로 지연 초기화를 이용해 무거운 준비 작업을 처음 사용할 때로 미루기도 한다. `static` 블록이 언제 실행되는지 아는 것이 그 출발점이다.
- `java Main.java` 단일 파일 실행은 짧은 실험과 도구 스크립트에 적합하다. JDK 17에서는 파일 하나만 컴파일하므로 여러 파일로 된 프로그램에는 맞지 않는다.
- 한계: 이 강의의 클래스 로더 설명은 내장 로더 세 개에 한정한 개요다. 프레임워크와 애플리케이션 서버는 자기만의 클래스 로더를 만들어 다른 위임 규칙을 쓰기도 한다. 실행 중 같은 이름의 클래스가 로더별로 따로 존재할 수 있다는 점(클래스는 이름과 정의한 로더의 쌍으로 구별된다)도 이 과정의 범위를 넘는다.
- 한계: JDK 9부터 도입된 모듈 경로(`--module-path`)는 클래스패스와 다른 규칙으로 클래스를 찾는다. 이 과정의 단원 실습은 모두 클래스패스를 쓴다.

## 자기 설명 확인 문제

**Q1.** `import util.Config;`가 파일 맨 위에 있는데도 X01에서 "4. Config 클래스 초기화"가 2번과 3번 뒤에 출력되는 이유는 무엇인가? 이 순서는 왜 JVM 구현이 달라도 같다고 말할 수 있는가?

<details><summary>모범 설명 보기</summary>

`import`는 컴파일러에게 짧은 이름 `Config`가 `util.Config`를 뜻한다고 알려 주는 선언일 뿐 클래스 파일에 남지 않으므로 실행 중에는 아무 일도 하지 않는다. `Config`의 초기화는 JLS 12.4.1에 따라 `Config`에 선언된 static 메서드 `limit()`가 처음 호출되기 직전에 일어난다. 그 호출이 3번 출력 다음 줄에 있으므로 4번이 그 자리에 나온다. 로딩 시점은 구현에 재량이 있지만 초기화 시점은 명세가 정확히 정하므로, 초기화 때 실행되는 `static` 블록의 출력 순서는 어느 구현에서나 같다.

</details>

**Q2.** `javac -d out`으로 컴파일한 `app.Main`을 `cd out/app` 후 `java Main`으로 실행하면 왜 `wrong name: app/Main`이 나오는가? 어떻게 실행해야 하는가?

<details><summary>모범 설명 보기</summary>

클래스패스가 현재 디렉터리 `out/app`이므로 JVM은 `Main`이라는 이름을 `out/app/Main.class` 파일로 찾는다. 파일은 있지만 그 안에 기록된 클래스 이름은 패키지를 포함한 `app/Main`이어서 요청한 이름 `Main`과 다르다. JVM은 파일을 찾은 뒤 파일 안의 이름이 요청과 일치하는지도 확인하므로 실패한다. 패키지 경로의 시작점인 `out`을 클래스패스로 주고 정규화된 이름으로 `java -cp out app.Main`처럼 실행해야 한다.

</details>

**Q3.** `main`에서 `static`을 빼면 컴파일은 되는데 실행은 거부된다. 왜 컴파일러는 이것을 막지 않고, 왜 실행기는 static을 요구하는가?

<details><summary>모범 설명 보기</summary>

`public void main(String[] args)`는 언어 문법상 평범한 인스턴스 메서드이고, 어떤 클래스든 `main`이라는 이름의 인스턴스 메서드를 가질 수 있으므로 컴파일러가 막을 이유가 없다. "이 메서드를 프로그램의 시작점으로 쓴다"는 것은 `java` 명령으로 실행할 때만 생기는 요구이므로 검사도 실행기가 한다. 실행이 시작되는 순간에는 그 클래스의 객체가 하나도 없어서 인스턴스 메서드를 부를 대상이 없다. 객체 없이 클래스 이름만으로 호출할 수 있는 static 메서드여야 시작점이 될 수 있다.

</details>

**Q4.** `Main`과 `text.Label`을 함께 컴파일한 뒤 `Label`의 메서드 이름만 바꿔 `Label.java`만 다시 컴파일했다. 실행하면 왜 `main 시작`이 먼저 출력된 다음에 `NoSuchMethodError`가 나는가?

<details><summary>모범 설명 보기</summary>

`Main.class`에는 "`text.Label`의 `box(String)`"라는 기호 참조가 이름으로 기록되어 있고, 이 참조를 실제 메서드와 연결하는 해석은 실행 중에 일어난다. JLS는 링크 오류를 프로그램이 그 대상을 실제로 필요로 하는 지점에서 던지도록 요구한다. `main`의 첫 줄은 `Label`을 쓰지 않으므로 정상 실행되어 `main 시작`이 출력되고, `Label.box`를 호출하는 줄에서 새 `Label.class`에 그 메서드가 없다는 것이 드러나 `NoSuchMethodError`가 난다. 컴파일 시점의 확인은 실행 시점의 클래스 파일을 보장하지 않는다.

</details>

**Q5.** 같은 반복 계산을 처음 몇 번 실행할 때와 수만 번 실행한 뒤의 속도가 다를 수 있는 이유를 HotSpot 기준으로 설명하라. 이것은 명세가 보장하는 동작인가?

<details><summary>모범 설명 보기</summary>

HotSpot은 바이트코드를 처음에는 인터프리터로 한 명령씩 해석해 실행하고, 호출과 반복 횟수를 세어 자주 실행되는 메서드를 JIT 컴파일러로 기계어로 번역한 뒤 그 기계어를 실행한다. 그래서 충분히 반복된 뒤에는 같은 코드가 더 빨리 실행될 수 있다. 이것은 HotSpot 구현의 동작이다. JVM 명세는 바이트코드의 의미만 정하고 인터프리터나 JIT의 사용 여부는 정하지 않는다. 명세가 보장하는 것은 실행 방식과 상관없이 결과가 같다는 것뿐이다.

</details>

## 관련 실습

- [J01-E04 패키지로 나뉜 두 클래스 프로그램 구성](exercise:J01-E04): 패키지 선언과 디렉터리 구조를 맞추고 다른 클래스의 static 메서드를 호출하는 두 파일 프로그램을 만든다. 플랫폼은 `app/Main.java`를 `app.Main`으로 실행한다. 이 강의의 "패키지 선언과 디렉터리가 어긋날 때"와 "실패 원인 점검 순서"를 옆에 두고 푼다.

풀다가 실행 결과에 `Could not find or load main class`나 `cannot find symbol`이 나오면 먼저 메시지가 실행 단계(stderr)에서 나왔는지 컴파일 단계에서 나왔는지 구분한다. 플랫폼 화면에서 이 둘을 읽는 방법은 다음 강의 [플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)에서 다룬다.

## 참고 자료

- [The Java Language Specification, Java SE 17, Chapter 12. Execution](https://docs.oracle.com/javase/specs/jls/se17/html/jls-12.html): 12.1의 실행 시작 순서, 12.2~12.3의 로딩과 링크, 12.4.1의 초기화 시점.
- [The Java Language Specification, Java SE 17, Chapter 7. Packages and Modules](https://docs.oracle.com/javase/specs/jls/se17/html/jls-7.html): 패키지 선언과 7.5의 import 선언.
- [The Java Virtual Machine Specification, Java SE 17, Chapter 5. Loading, Linking, and Initializing](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-5.html): JVM 관점의 로딩, 링크, 초기화와 클래스 로더.
- [The Java Virtual Machine Specification, Java SE 17, Chapter 4. The class File Format](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-4.html): 4.10절 바이트코드 검증.
- [Java SE 17 Tools: The java Command](https://docs.oracle.com/en/java/javase/17/docs/specs/man/java.html): `-cp`, 소스 파일 실행 모드, `-Xint`, `-Xlog` 옵션.
- [Java SE 17 API: java.lang.ClassLoader](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/ClassLoader.html): 위임 모델과 내장 클래스 로더.
- [JEP 330: Launch Single-File Source-Code Programs](https://openjdk.org/jeps/330): `java Hello.java` 실행 방식의 설계와 제약.
