---
id: J01-L01
unit: J01
title: Java 플랫폼과 JDK의 구성
order: 1
summary: JDK·JRE·JVM이 각각 무엇을 포함하고 무엇을 입력받아 무엇을 내놓는지 구분하고, Java SE 명세와 그 구현(OpenJDK, HotSpot, 배포판)의 경계, LTS가 지원 정책이라는 점과 이 과정이 Java 17을 쓰는 이유, javac·java·javap·jshell의 용도, "한 번 작성하면 어디서나 실행"의 실제 의미와 한계를 정리한다.
objectives:
  - JDK, JRE, JVM의 포함 관계를 그림으로 그리고 각 구성 요소의 입력과 출력을 설명한다
  - Java SE 명세(JLS, JVMS, API 명세)와 구현(OpenJDK, HotSpot, 배포판)을 구분해 어떤 동작이 명세상 보장이고 어떤 동작이 구현 세부사항인지 판별한다
  - LTS가 언어 명세가 아니라 배포·지원 정책이라는 점을 설명하고 이 과정이 Java 17을 쓰는 근거를 말한다
  - javac, java, javap, jshell을 용도에 맞게 골라 실행한다
  - 바이트코드의 이식성과 플랫폼별 JVM의 관계를 근거로 "한 번 작성하면 어디서나 실행"의 의미와 한계를 설명한다
prerequisites: []
estimated_minutes: 45
related_exercises: [J01-E01]
examples: [J01-L01-X01, J01-L01-X02, J01-L01-X03, J01-L01-X04]
references:
  - {title: "The Java Language Specification, Java SE 17 Edition", url: "https://docs.oracle.com/javase/specs/jls/se17/html/index.html"}
  - {title: "The Java Virtual Machine Specification, Java SE 17 Edition, Chapter 2. The Structure of the Java Virtual Machine", url: "https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-2.html"}
  - {title: "Java SE 17 API Specification", url: "https://docs.oracle.com/en/java/javase/17/docs/api/index.html"}
  - {title: "JDK 17 Tool Specifications: javac", url: "https://docs.oracle.com/en/java/javase/17/docs/specs/man/javac.html"}
  - {title: "JDK 17 Tool Specifications: java", url: "https://docs.oracle.com/en/java/javase/17/docs/specs/man/java.html"}
  - {title: "JDK 17 Tool Specifications: jshell", url: "https://docs.oracle.com/en/java/javase/17/docs/specs/man/jshell.html"}
  - {title: "OpenJDK: JDK 17", url: "https://openjdk.org/projects/jdk/17/"}
  - {title: "OpenJDK: HotSpot Group", url: "https://openjdk.org/groups/hotspot/"}
  - {title: "JEP 400: UTF-8 by Default", url: "https://openjdk.org/jeps/400"}
  - {title: "Oracle Java SE Support Roadmap", url: "https://www.oracle.com/java/technologies/java-se-support-roadmap.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- JDK, JRE, JVM 중 무엇이 무엇을 포함하는지 그림으로 그리고, 각 구성 요소가 무엇을 입력받아 무엇을 내놓는지 말한다.
- "Java"라는 이름이 가리키는 명세(언어 명세, JVM 명세, API 명세)와 구현(OpenJDK, HotSpot, 여러 배포판)을 구분하고, 어떤 동작에 의존해도 되는지 판단한다.
- LTS가 언어 기능이 아니라 배포판 제공자의 지원 정책이라는 점을 설명하고, 이 과정이 Java 17을 기준으로 삼는 이유를 말한다.
- `javac`, `java`, `javap`, `jshell` 중 상황에 맞는 도구를 고르고 각 도구의 입력과 출력을 예측한다.
- "한 번 작성하면 어디서나 실행(Write once, run anywhere)"이 정확히 무엇의 이식성을 말하는지, 그리고 어디서 깨지는지 설명한다.

## 선수 지식

이 강의는 과정의 첫 강의이므로 앞선 Java 강의를 전제하지 않는다. 다음 정도만 가정한다.

- 다른 언어로 프로그램을 작성해 실행하고, 표준 입출력으로 결과를 확인해 본 경험.
- 터미널(명령 프롬프트, PowerShell 등)에서 디렉터리를 이동하고 명령을 실행하는 방법.

예제는 모두 다음 틀 안에 출력문과 아주 단순한 계산만 넣는다.

```java
public class Main {
    public static void main(String[] args) {
        // 여기에 문장을 쓴다
    }
}
```

이 틀의 각 단어가 무엇을 뜻하는지는 뒤에서 나누어 정식으로 설명한다. `main`의 시그니처와 JVM이 `main`을 찾는 과정은 [클래스 로딩과 프로그램 실행](lesson:J01-L03), 클래스는 J06, 메서드는 J05, `int` 같은 변수와 자료형은 J02에서 다룬다. 여기서는 주어진 형태를 그대로 사용한다. `System.out.println(...)`은 괄호 안의 값을 한 줄로 출력하는 문장이라는 것만 알면 된다(출력 방법은 [플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)에서 정리한다).

## 개념과 배경

### "Java"가 가리키는 세 가지

일상적으로 "Java"라고 부르는 것은 서로 다른 세 층위를 섞어 부르는 말이다.

1. **명세(specification)**: 무엇이 올바른 Java 프로그램이고 그것이 어떻게 동작해야 하는지를 글로 정한 문서다. Java SE 플랫폼의 핵심 명세는 셋이다.
   - **JLS(The Java Language Specification)**: 소스 코드의 문법과 의미. 예를 들어 `int`가 32비트 2의 보수 정수라는 것, 어떤 프로그램이 컴파일 오류인지가 여기 정해져 있다.
   - **JVMS(The Java Virtual Machine Specification)**: JVM이 읽는 class 파일의 형식과 바이트코드 명령 각각의 의미.
   - **Java SE API 명세**: `System.out.println`, `String`, `java.util` 같은 표준 라이브러리의 클래스와 메서드가 지켜야 할 계약.
2. **구현(implementation)**: 명세를 실제로 동작하는 프로그램으로 만든 것이다. **OpenJDK**는 Java SE의 오픈소스 구현을 만드는 프로젝트이고, 그 안의 JVM 구현 이름이 **HotSpot**이다. HotSpot 말고도 Eclipse OpenJ9 같은 다른 JVM 구현이 있다.
3. **배포판(distribution)**: 구현의 소스 코드를 빌드해 설치 파일로 나누어 주는 것이다. Oracle JDK, Eclipse Temurin, Amazon Corretto 등이 있으며 대부분 OpenJDK 소스를 바탕으로 한다. 배포판마다 빌드 옵션, 함께 넣는 도구, 업데이트를 제공하는 기간이 다를 수 있다.

이 구분이 중요한 이유는 "어떤 동작에 기대어 코드를 써도 되는가"가 여기서 갈리기 때문이다. 명세가 정한 동작은 호환 구현이라면 어디서나 같아야 한다. 구현이 정한 동작(어떤 최적화를 하는지, 오류 메시지의 문구, 메모리를 어떻게 배치하는지)은 JVM 구현이나 버전에 따라 달라질 수 있다. 이 과정의 강의는 두 경우를 "명세상 보장"과 "HotSpot 구현 세부사항"처럼 구분해 적는다.

### 왜 기계어가 아니라 바이트코드인가

C 같은 언어는 보통 컴파일러가 소스를 특정 CPU와 운영체제용 기계어로 바로 번역한다. 결과물은 빠르지만 Windows x64용 실행 파일은 Linux나 ARM 기반 macOS에서 그대로 실행되지 않는다. 플랫폼마다 따로 컴파일하고 따로 배포해야 한다.

Java는 번역을 두 단계로 나눈다. `javac`는 소스를 특정 CPU에 묶이지 않은 중간 형식인 **바이트코드**로 번역해 `.class` 파일에 담는다. 실행할 때는 그 플랫폼용으로 만들어진 JVM이 바이트코드를 읽어 해석하거나, 실행 중에 그 플랫폼의 기계어로 번역한다(JIT 컴파일, [클래스 로딩과 프로그램 실행](lesson:J01-L03)에서 다룬다). 플랫폼 차이를 JVM이 떠맡으므로 개발자는 class 파일 하나를 만들어 여러 플랫폼에 배포할 수 있다. 대가로 프로그램을 실행하려면 대상 컴퓨터에 JVM이 있어야 하고, 시작할 때 JVM을 띄우는 시간이 든다.

### JDK, JRE, JVM

| 구성 요소 | 정체 | 입력 | 출력 또는 하는 일 |
|---|---|---|---|
| JVM | class 파일을 실행하는 가상 기계. 플랫폼마다 따로 빌드된 네이티브 프로그램이다 | `.class` 파일(바이트코드) | 클래스를 적재·검증하고 바이트코드를 실행한다 |
| JRE | JVM + 표준 클래스 라이브러리(`java.lang`, `java.util` 등). 프로그램을 **실행**하는 데 필요한 것 | 컴파일된 프로그램 | 프로그램 실행 환경을 제공한다 |
| JDK | JRE에 해당하는 실행 환경 + 개발 도구(`javac`, `javap`, `jshell`, `jar`, `javadoc` 등) | `.java` 소스, `.class` 파일 | 컴파일, 분석, 실행, 패키징을 모두 한다 |

포함 관계는 JDK ⊃ (실행 환경 ⊃ JVM) 이다. JDK를 설치하면 JVM도 함께 설치된다. 과거에는 JDK 안에 `jre`라는 하위 디렉터리가 있었고 JRE만 따로 설치하는 패키지도 흔했다. JDK 9에서 표준 라이브러리가 모듈로 나뉜 뒤 JDK 디렉터리 구조가 바뀌었고, Oracle은 JDK 11부터 별도의 JRE 패키지를 내지 않는다. 대신 `jlink` 도구로 필요한 모듈만 담은 실행 환경을 만들 수 있다. 일부 배포판(예: Eclipse Temurin)은 지금도 JRE 패키지를 따로 제공한다. 그래서 오늘날 "JRE"는 특정 설치 파일의 이름이라기보다 "실행에 필요한 부분"을 가리키는 개념으로 이해하는 편이 정확하다.

### LTS와 Java 17

Java SE는 2018년의 Java 10부터 6개월마다 기능 릴리스(feature release)를 낸다. 버전 번호의 첫 숫자(17, 21 등)가 기능 릴리스 번호다. 각 기능 릴리스에는 이후 보안·버그 수정을 담은 업데이트 릴리스(17.0.1, 17.0.2, …)가 이어진다. 업데이트 릴리스는 언어와 API 명세를 바꾸지 않는다. Java 17로 컴파일되는 프로그램은 17.0.1에서도 17.0.20에서도 같은 명세를 따른다.

**LTS(Long-Term Support)**는 이 가운데 일부 기능 릴리스를 골라 업데이트를 오랜 기간 제공하겠다는 **배포판 제공자의 지원 정책**이다. JLS나 JVMS 어디에도 LTS라는 개념은 없다. Java 17이 LTS라고 해서 LTS 전용 언어 기능이 있는 것도 아니고, LTS가 아닌 Java 18이 "불완전한" Java인 것도 아니다. Oracle과 주요 OpenJDK 배포판은 8, 11, 17, 21, 25를 LTS로 지정해 왔지만, 업데이트를 몇 년 동안 제공하는지는 제공자마다 따로 정하고 유료 지원 여부도 다르다. 기간이 필요하면 사용하는 배포판의 공식 지원 일정표를 확인해야 한다.

이 과정은 Java 17을 기준으로 한다. 근거는 다음과 같다.

- LTS로 지정된 릴리스라서 여러 배포판이 장기간 업데이트를 제공하고, 실무 서버에서 널리 쓰인다.
- 과정 후반의 Spring 단원이 쓰는 Spring Framework 6과 Spring Boot 3은 Java 17 이상을 최소 요구 사항으로 둔다.
- 과정에서 다루는 `switch` 식(J03), 레코드, `instanceof` 패턴 매칭, 봉인(sealed) 클래스가 모두 Java 17에 정식 기능으로 들어 있다.
- 이 플랫폼의 채점 환경이 JDK 17로 고정되어 있다. Java 18 이후에 추가된 기능을 쓰면 여기서는 컴파일되지 않는다.

21, 25처럼 더 최신 LTS도 있다. Java 17용으로 작성한 코드는 대부분 더 최신 JDK에서도 그대로 컴파일되고 실행되지만, 제거된 API나 바뀐 기본값 때문에 예외가 생길 수 있다.

## 문법과 사용법

### 네 가지 JDK 도구

| 도구 | 입력 | 출력 | 언제 쓰는가 |
|---|---|---|---|
| `javac` | `.java` 소스 파일 | `.class` 파일, 또는 컴파일 오류 메시지 | 소스를 바이트코드로 번역할 때 |
| `java` | 클래스 이름(과 클래스패스) | 프로그램의 실행 결과 | JVM을 시작해 프로그램을 실행할 때 |
| `javap` | `.class` 파일 또는 클래스 이름 | 사람이 읽을 수 있는 클래스 구조와 바이트코드 | 컴파일 결과를 들여다볼 때 |
| `jshell` | 한 줄씩 입력하는 Java 코드 조각 | 각 조각의 평가 결과 | 식이나 API 동작을 빠르게 확인할 때 |

호스트에 JDK 17을 설치했다면 터미널에서 다음 순서로 실행할 수 있다(아래 "실행 예제"의 J01-L01-X01 소스를 `Main.java`로 저장했다고 가정한다).

```text
> javac Main.java          # 같은 디렉터리에 Main.class가 생긴다
> java Main                # 확장자 없이 "클래스 이름"을 준다
1단계: javac가 Main.java를 Main.class로 컴파일했다
2단계: JVM이 Main.class를 읽어 main을 실행하고 있다
180
> javap -c Main            # Main.class의 바이트코드를 출력한다
```

- `javac`가 성공하면 (경고가 없는 한) 아무것도 출력하지 않고 `Main.class`를 만든다. 실패하면 오류 메시지를 출력하고 오류가 있는 클래스의 class 파일을 만들지 않는다. 다만 예전에 성공한 컴파일이 남긴 `Main.class`는 지우지 않는다. 그래서 컴파일이 실패한 줄 모르고 `java Main`을 실행하면 고치기 전의 옛 프로그램이 실행될 수 있다(호스트 JDK 17로 확인). `javac`가 오류 없이 끝났는지 먼저 확인한다. `-d out`을 주면 결과를 `out` 디렉터리에 쓴다.
- `java`에 주는 것은 파일 경로가 아니라 **클래스 이름**이다. `java Main`은 "클래스패스에서 `Main`이라는 클래스를 찾아 `main`부터 실행하라"는 뜻이다. 클래스패스와 `java Main.java`처럼 소스 파일을 바로 주는 실행 방식은 [클래스 로딩과 프로그램 실행](lesson:J01-L03)에서 다룬다.
- `javap -c`가 보여 주는 바이트코드 읽는 법은 [javac와 바이트코드](lesson:J01-L02)에서 다룬다.
- `javac -version`과 `java -version`으로 두 도구의 버전을 확인할 수 있다. 출력 첫 줄에 `17.0.x` 형태의 버전이 나오는지 본다. 나머지 줄의 벤더 문자열과 빌드 번호는 배포판마다 다르다.

`jshell`은 클래스나 `main` 없이 코드 조각을 바로 평가하는 대화형 도구(REPL)다. 다음은 JDK 17.0.20의 `jshell`에 세 줄을 입력한 결과다.

```text
jshell> int lessons = 4;
lessons ==> 4

jshell> 45 * lessons
$2 ==> 180

jshell> /exit
|  Goodbye
```

식을 입력하면 결과를 `$2` 같은 임시 변수에 담아 보여 준다. 다만 `jshell`은 세미콜론을 생략해도 받아 주는 등 일반 소스 파일보다 규칙이 느슨하다. `jshell`에서 동작했다고 `.java` 파일에서도 그대로 컴파일된다고 가정하지 않는다.

이 플랫폼에서는 이 명령들을 직접 입력하지 않는다. 편집기에 `Main.java`를 작성하고 실행하면 플랫폼이 격리된 채점 환경(Docker 컨테이너 안의 JDK 17)에서 `javac`와 `java`를 차례로 실행해 결과를 보여 준다. 화면 사용법은 [플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)에서 설명한다.

## 동작 원리

### 소스에서 실행까지

```mermaid
flowchart LR
  SRC["Main.java (소스, 텍스트)"] --> JAVAC["javac (컴파일러)"]
  JAVAC -->|"성공"| CLS["Main.class (바이트코드)"]
  JAVAC -->|"실패"| CERR["컴파일 오류 메시지, class 파일 없음"]
  CLS --> LOAD
  subgraph JVM["JVM (java 명령이 시작)"]
    LOAD["클래스 로더: class 파일 읽기"] --> VERIFY["바이트코드 검증"]
    VERIFY --> EXEC["실행 엔진: 인터프리터와 JIT"]
  end
  LIB["표준 라이브러리 클래스 (java.lang 등)"] --> LOAD
  EXEC --> OUT["표준 출력, 또는 실행 중 예외"]
```

각 단계는 입력과 산출물이 분명하다.

| 단계 | 누가 | 입력 | 산출물 | 여기서 실패하면 |
|---|---|---|---|---|
| 컴파일 | `javac` | `.java` 소스 | `.class` 파일 | 컴파일 오류. 오류가 있는 클래스의 class 파일이 생기지 않아 실행 단계로 가지 못한다 |
| 적재 | JVM의 클래스 로더 | 클래스 이름, 클래스패스 | 메모리 안의 클래스 | 클래스를 찾지 못하거나 버전이 맞지 않아 시작하지 못한다 |
| 검증 | JVM의 검증기 | 적재된 바이트코드 | 안전하다고 확인된 클래스 | 형식이 깨진 바이트코드를 거부한다 |
| 실행 | JVM의 실행 엔진 | 검증된 바이트코드 | 프로그램의 동작과 출력 | 실행 중 예외(0으로 나누기 등) |

적재와 검증의 세부 과정은 [클래스 로딩과 프로그램 실행](lesson:J01-L03)에서 다룬다. 이 강의에서 기억할 것은 두 가지다. 첫째, `javac`와 JVM은 서로 다른 프로그램이고 그 사이를 잇는 것은 class 파일뿐이다. 둘째, 실패가 어느 단계에서 일어났는지 알면 고쳐야 할 대상이 정해진다. 컴파일 오류는 소스를, 실행 중 예외는 실행 시점의 값과 논리를 본다.

### JDK 구성 요소의 포함 관계

```mermaid
flowchart TB
  subgraph JDK["JDK"]
    subgraph TOOLS["개발 도구"]
      T1["javac"]
      T2["javap"]
      T3["jshell"]
      T4["jar, javadoc, jlink 등"]
    end
    subgraph RT["실행 환경 (흔히 JRE라고 부르는 부분)"]
      LAUNCH["java 실행기"]
      CL["표준 클래스 라이브러리"]
      subgraph VM["JVM (예: HotSpot)"]
        V1["클래스 로더"]
        V2["바이트코드 검증기"]
        V3["인터프리터, JIT 컴파일러"]
        V4["가비지 컬렉터"]
      end
    end
  end
```

JVM 안의 구성(인터프리터, JIT 컴파일러, 가비지 컬렉터)은 HotSpot 기준의 대략적인 그림이다. JVMS는 JVM이 무엇을 해야 하는지(class 파일을 어떻게 해석하고 각 명령이 무슨 일을 하는지)를 정하지만, JIT 컴파일을 할지, 가비지 컬렉션을 어떤 알고리즘으로 할지는 정하지 않는다. 이런 부분은 구현 세부사항이다.

### 명세상 보장과 구현 세부사항

다음 표는 같은 "Java의 동작"이라도 근거가 어디에 있는지를 구분한 예다.

| 동작 | 근거 | 의존해도 되는가 |
|---|---|---|
| `int`는 32비트 2의 보수 정수이고 범위는 -2147483648 ~ 2147483647이다 | 명세상 보장 (JLS 4.2) | 된다. 어느 호환 구현에서나 같다 |
| 정수를 0으로 나누면 `ArithmeticException`이 발생한다 | 명세상 보장 (JLS 15.17.2) | 된다 |
| class 파일의 형식, 각 바이트코드 명령의 의미 | 명세상 보장 (JVMS 4장, 6장) | 된다 |
| 자주 실행되는 메서드를 기계어로 컴파일하는 시점과 방법 | HotSpot 구현 세부사항 | 성능에 영향을 주지만 결과에 의존하면 안 된다 |
| `-XX:+UseSerialGC` 같은 `-XX:` 옵션 | HotSpot 구현 세부사항 | 다른 JVM 구현에서는 없을 수 있다 |
| 예외 메시지의 문구 | 대부분 구현 세부사항 | 사람이 읽는 용도로만 쓴다 |

이 플랫폼은 학습자 코드를 실행할 때 `-XX:+UseSerialGC`를 붙인다. 채점 환경이 HotSpot이기 때문에 쓸 수 있는 옵션이며, 이런 옵션이 프로그램의 출력 결과를 바꾸지는 않는다.

### "한 번 작성하면 어디서나 실행"의 실제 의미

이 구호가 보장하는 것은 **바이트코드의 이식성**이다. 같은 `.class` 파일은 그 버전을 지원하는 어떤 호환 JVM에서도 같은 의미로 실행된다. 반대로 JVM 자체는 이식되지 않는다. Windows x64용 `java.exe`와 Linux x64용 `java`, macOS ARM용 `java`는 각각 그 플랫폼의 기계어로 만들어진 별개의 프로그램이다. 이식성의 비용은 플랫폼마다 JVM을 따로 만드는 배포판 제공자가 치른다.

이 보장에는 경계가 있다.

1. **class 파일 버전**: JDK 17의 `javac`는 기본적으로 주 버전(major version) 61의 class 파일을 만들고, JVM은 자기가 아는 버전까지만 읽는다. 이 과정의 제작 환경에서 class 파일 머리의 버전 바이트를 Java 18에 해당하는 62로 바꾼 뒤 JDK 17의 `java`로 실행하면 다음과 같이 시작 단계에서 실패한다.

   ```text
   Error: LinkageError occurred while loading main class Main
   	java.lang.UnsupportedClassVersionError: Main has been compiled by a more recent version of the Java Runtime (class file version 62.0), this version of the Java Runtime only recognizes class file versions up to 61.0
   ```

   새 JDK로 컴파일한 프로그램을 옛 JVM에서 돌려야 하면 `javac --release 11`처럼 대상 버전을 지정해 컴파일한다(이때는 Java 11에 없는 언어 기능과 API를 쓸 수 없다).
2. **실행 환경에 대한 의존**: 바이트코드의 의미는 같아도 프로그램이 만나는 환경은 다르다. 파일 경로 구분자(`\`와 `/`), 줄바꿈 문자, 존재하는 파일, 환경 변수가 플랫폼과 컴퓨터마다 다르다. 특히 Java 17에서는 문자를 바이트로 바꿀 때 쓰는 기본 문자 집합이 운영체제와 로캘에 따라 정해진다. 이 과정의 제작 환경(한국어 Windows 11, JDK 17)에서 `file.encoding`의 기본값은 `MS949`였다. 그래서 같은 프로그램이 한국어 Windows 콘솔과 Linux 서버에서 한글을 다르게 읽고 쓸 수 있다. Java 18부터는 JEP 400에 따라 기본값이 UTF-8로 바뀌었다. 이 플랫폼은 컴파일에 `-encoding UTF-8`, 실행에 `-Dfile.encoding=UTF-8`을 명시해 이 차이를 없앤다.
3. **네이티브 코드와 외부 프로그램**: JNI 등으로 C 라이브러리를 부르거나 운영체제 명령을 실행하는 프로그램은 그 부분이 플랫폼에 묶인다.
4. **시간과 순서**: 실행 속도, 스레드 실행 순서처럼 명세가 정하지 않은 것은 플랫폼과 실행마다 다를 수 있다.

정리하면 "어디서나 실행"은 "바이트코드의 의미가 어디서나 같다"는 뜻이지 "프로그램이 어떤 환경에서든 같은 결과를 낸다"는 뜻이 아니다.

## 실행 예제

{{example:J01-L01-X01}}

이 예제는 위의 흐름도를 한 바퀴 도는 가장 작은 프로그램이다. 플랫폼은 `Main.java`를 `javac`로 컴파일해 `Main.class`를 만들고, `java Main`으로 JVM을 시작해 `main`부터 문장을 위에서 아래로 실행한다. 출력의 처음 두 줄은 소스에 적힌 문자열을 그대로 출력한 것이다. 문자열이 출력되었다는 사실 자체가 컴파일이 성공했다는 증거다. 컴파일이 실패하면 JVM은 시작조차 하지 않기 때문이다.

세 번째 줄 `180`은 `45 * 4`의 결과다. 이 값은 소스 파일 어디에도 적혀 있지 않다. 같은 소스를 호스트의 JDK 17로 컴파일해 `javap -c Main`으로 보면 `main` 안에 `bipush 45`와 `imul`(정수 곱셈) 명령이 들어 있다. `javac`는 곱셈을 하라는 명령을 class 파일에 적었을 뿐이고 실제 곱셈은 JVM이 실행 중에 했다. 컴파일 시점에 하는 일과 실행 시점에 하는 일이 다르다는 점은 [javac와 바이트코드](lesson:J01-L02)에서 바이트코드를 한 줄씩 읽으며 확인한다.

{{example:J01-L01-X02}}

이 예제는 실행 중인 JVM에게 "어떤 명세를 구현하는가"를 묻는다. `System.getProperty("...")`는 JVM이 시작할 때 정해 둔 시스템 속성 값을 문자열로 돌려준다(API 사용법은 J05 이후에 자연스럽게 익힌다).

- `Runtime.version().feature()`는 기능 릴리스 번호만 돌려주므로 채점 환경의 JDK가 17.0.x 중 어느 업데이트로 바뀌어도 `17`이다.
- `java.specification.version`은 이 런타임이 구현하는 Java SE API 명세의 버전, `java.vm.specification.version`은 구현하는 JVM 명세의 버전이다. 둘 다 `17`이다.
- `java.class.version`의 `61.0`은 이 JVM이 읽을 수 있는 class 파일의 최고 버전이다. 위에서 본 `UnsupportedClassVersionError` 메시지의 "up to 61.0"과 같은 값이다. [javac와 바이트코드](lesson:J01-L02)에서 class 파일 머리에 적힌 61을 직접 확인한다.

일부러 출력하지 않은 값도 있다. `java.version`(예: 17.0.20), `java.vendor`, `java.vm.name`, `java.home`은 **구현과 설치**에 대한 정보라서 배포판, 업데이트, 설치 경로에 따라 달라진다. 명세 버전은 바뀌지 않고 구현 정보는 바뀔 수 있다는 차이가 앞 절의 명세와 구현 구분 그대로다.

## 오류 예제

{{example:J01-L01-X03}}

플랫폼에서 실행하면 컴파일러 출력은 다음과 같고 표준 출력은 비어 있다.

```text
src/Main.java:7: error: cannot find symbol
        System.out.printn("철자가 틀린 출력문");
                  ^
  symbol:   method printn(String)
  location: variable out of type PrintStream
1 error
```

`src/Main.java:7`은 오류가 있는 파일과 줄 번호다(플랫폼은 소스를 `src/` 디렉터리에 두고 컴파일한다). `javac`는 `System.out`이 가리키는 `PrintStream`에 `printn`이라는 메서드가 없다는 것을 컴파일 시점에 알아낸다. 주목할 점은 **5번 줄의 정상적인 출력문도 출력되지 않았다**는 것이다. 오류가 한 줄에만 있어도 `javac`는 `Main.class`를 만들지 않고, 플랫폼은 컴파일이 실패하면 실행 단계로 넘어가지 않으므로 JVM이 실행할 대상이 없다. 실패 지점은 흐름도의 첫 단계다.

{{example:J01-L01-X04}}

이번에는 컴파일이 성공하고, 실행 결과는 다음과 같다.

```text
나눗셈 직전
Exception in thread "main" java.lang.ArithmeticException: / by zero
	at Main.main(Main.java:9)
```

첫 줄 `나눗셈 직전`은 표준 출력, 나머지는 표준 오류에 나온 것이다. `total / people`은 문법과 타입 면에서 올바른 식이므로 `javac`는 정수 나눗셈 명령을 담은 class 파일을 정상적으로 만들었다. `people`이 0이라는 사실은 실행해야 확정되고, JVM이 나눗셈 명령을 실행하는 순간 JLS 15.17.2와 JVMS가 정한 대로 `ArithmeticException`을 던졌다. 예외를 처리하는 코드가 없으므로 프로그램은 0이 아닌 종료 코드로 끝나고 9번 줄 다음의 출력문은 실행되지 않는다. 실패 지점은 흐름도의 마지막 단계(실행)다.

두 오류 예제를 나란히 보면 판별 기준이 보인다. 출력이 하나도 없고 `error:`로 시작하는 줄과 오류 개수가 나오면 컴파일 단계의 실패다. 일부 출력이 나온 뒤 `Exception in thread "main"`이 나오면 실행 단계의 실패다. 이 구분을 메시지 단위로 연습하는 것은 [플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)와 [J01-E02 컴파일 오류와 런타임 오류 구분](exercise:J01-E02)에서 한다.

## 흔한 오해와 실패 원인

**오해 1. "JDK와 JVM은 따로 설치해야 한다."**
JDK에는 실행 환경과 JVM이 들어 있다. JDK 하나만 설치하면 컴파일과 실행을 모두 할 수 있다. 반대로 실행 환경만 있는 컴퓨터에는 `javac`가 없다.

**오해 2. "`javac`가 기계어를 만든다."**
`javac`가 만드는 것은 특정 CPU에 묶이지 않은 바이트코드다. 기계어는 실행 중에 JVM이 만든다(HotSpot의 경우 JIT 컴파일러가 자주 실행되는 코드를 기계어로 번역한다). 그래서 같은 class 파일이 여러 플랫폼에서 실행된다.

**오해 3. "`java Main.class`로 실행한다."**
`java`는 클래스 이름을 받는다. JDK 17에서 `java Main.class`를 실행하면 `Main.class`라는 이름의 클래스를 찾다가 `Error: Could not find or load main class Main.class`와 `Caused by: java.lang.ClassNotFoundException: Main.class`를 출력하고 끝난다. 확장자를 빼고 `java Main`으로 실행한다.

**오해 4. "LTS 버전에만 들어 있는 기능이 있다" 또는 "LTS가 아닌 버전은 정식 Java가 아니다."**
LTS는 업데이트를 얼마나 오래 받을 수 있는지에 관한 배포판의 정책이다. 언어 기능은 기능 릴리스 번호(17, 18, …)로 정해지고, 모든 기능 릴리스는 각자의 Java SE 명세를 가진 정식 릴리스다.

**오해 5. "Java 프로그램은 어느 컴퓨터에서 실행해도 결과가 같다."**
바이트코드의 의미는 같지만 파일 경로, 기본 문자 집합, 줄바꿈, 실행 속도와 스레드 순서는 환경에 따라 다르다. 한국어 Windows에서 한글이 깨지는 문제가 대표적인 예다.

**실패 원인: 설치된 JDK가 여러 개일 때.** 한 컴퓨터에 JDK 11과 17이 함께 설치되어 있으면 `javac`는 17을, `java`는 11을 가리키는 일이 생긴다. 그러면 방금 컴파일한 프로그램이 `UnsupportedClassVersionError`로 실행되지 않는다. `javac -version`과 `java -version`을 둘 다 확인하고, 운영체제의 `PATH`에서 어느 JDK의 `bin` 디렉터리가 먼저 나오는지 본다.

## 실무 적용과 한계

실무 팀은 "Java 17"이라고만 정하지 않고 배포판과 업데이트 범위까지 정한다. 개발자 PC, 빌드 서버, 운영 서버가 같은 기능 릴리스를 쓰지 않으면 앞에서 본 버전 오류나 미묘한 동작 차이가 생기기 때문이다. 빌드 도구(Gradle, Maven)에는 대상 Java 버전을 적어 두고, 컨테이너로 배포할 때는 JDK 17 기반 이미지의 태그를 고정한다. 이 플랫폼이 채점 환경의 JDK 17 Docker 이미지를 특정 버전으로 고정해 두는 것도 같은 이유다. 운영 환경에는 개발 도구가 필요 없으므로 JRE 패키지나 `jlink`로 만든 작은 실행 환경만 넣어 이미지 크기와 공격 표면을 줄이기도 한다.

업데이트 릴리스(17.0.x)는 보안 수정을 담고 있으므로 같은 기능 릴리스 안에서는 꾸준히 올린다. 기능 릴리스를 올리는 일(17에서 21로)은 라이브러리 호환성과 제거된 API를 확인한 뒤 계획적으로 한다.

명세와 구현을 구분하는 습관은 디버깅에서 바로 쓰인다. 예외 메시지의 문구나 성능 특성은 JDK 업데이트로 바뀔 수 있으므로 테스트에서 메시지 문자열 전체를 비교하거나 실행 시간에 의존하는 로직을 짜지 않는다. 반대로 정수 연산 결과나 예외의 종류처럼 명세가 정한 것은 근거로 삼을 수 있다.

한계도 분명하다. 이 강의의 JVM 내부 그림은 HotSpot을 기준으로 한 개념 모형이다. 다른 JVM 구현은 내부 구성이 다를 수 있으며, 프로그램이 의존해도 되는 것은 JLS와 JVMS가 정한 동작뿐이다. 또 LTS 지원 기간, 배포판의 라이선스 조건 같은 정책은 시간이 지나며 바뀌므로 이 교재에 날짜를 적지 않았다. 필요할 때 각 제공자의 공식 지원 일정표를 확인한다.

## 자기 설명 확인 문제

**Q1.** JDK만 설치한 컴퓨터에서 `java Main`이 동작하는 이유를 JDK, JRE, JVM의 포함 관계로 설명하라. 반대로 실행 환경만 있는 컴퓨터에서 `javac`를 쓸 수 없는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

JDK는 개발 도구와 실행 환경을 함께 담고 있고, 실행 환경은 다시 JVM과 표준 클래스 라이브러리를 담는다. 그래서 JDK를 설치하면 `java` 실행기와 JVM이 함께 설치되어 `java Main`으로 class 파일을 실행할 수 있다. `javac`는 개발 도구에 속하므로 실행에 필요한 부분만 담은 실행 환경에는 들어 있지 않다. 실행 환경은 이미 컴파일된 class 파일을 실행하는 것까지만 책임진다.

</details>

**Q2.** Windows에서 컴파일한 `Main.class`를 Linux 서버로 복사해 실행할 수 있는 이유는 무엇인가? 이때 Linux 서버에도 반드시 있어야 하는 것은 무엇이며, 왜 그것은 Windows의 것을 복사해 쓸 수 없는가?

<details><summary>모범 설명 보기</summary>

`javac`가 만드는 바이트코드는 특정 CPU와 운영체제에 묶이지 않은 형식이고, 그 의미는 JVMS가 정한다. 그래서 같은 class 파일을 어느 호환 JVM에서나 같은 의미로 실행할 수 있다. Linux 서버에는 Linux용으로 빌드된 JVM(실행 환경)이 있어야 하고, class 파일의 버전이 그 JVM이 읽을 수 있는 범위 안이어야 한다. JVM 자체는 바이트코드가 아니라 각 플랫폼의 기계어로 만든 네이티브 프로그램이므로 Windows용 JVM을 Linux에서 실행할 수는 없다. 이식되는 것은 바이트코드이고, 플랫폼 차이는 플랫폼마다 따로 만든 JVM이 흡수한다.

</details>

**Q3.** 동료가 "Java 17은 LTS라서 18보다 기능이 안정적이고 더 많다"고 말했다. 이 말에서 틀린 부분을 지적하고, 그럼에도 이 과정과 많은 실무 팀이 17 같은 LTS 릴리스를 고르는 진짜 이유를 설명하라.

<details><summary>모범 설명 보기</summary>

LTS는 언어 명세의 개념이 아니라 배포판 제공자가 업데이트 릴리스를 오래 제공하겠다는 지원 정책이다. 언어 기능은 기능 릴리스 번호로 정해지므로 18은 17의 기능에 자기 릴리스의 변경을 더한 것이고, 17에만 있는 "LTS 기능"은 없다. LTS를 고르는 이유는 기능이 아니라 운영 관점에 있다. 보안 수정이 담긴 업데이트를 오랜 기간 받을 수 있어 6개월마다 기능 릴리스를 올리지 않아도 되고, 많은 라이브러리와 프레임워크(예: Spring Boot 3의 최소 요구 사항이 Java 17)가 LTS를 기준으로 지원 범위를 정하기 때문이다.

</details>

**Q4.** 오류 예제 J01-L01-X03에서는 5번 줄의 정상 출력문조차 출력되지 않았지만, J01-L01-X04에서는 `나눗셈 직전`이 출력된 뒤에 실패했다. 이 차이를 소스에서 실행까지의 단계로 설명하라.

<details><summary>모범 설명 보기</summary>

X03의 오류는 존재하지 않는 메서드 이름이라서 `javac`가 컴파일 단계에서 발견한다. 오류가 하나라도 있으면 `Main.class`가 만들어지지 않고 플랫폼은 실행 단계로 넘어가지 않으므로, JVM이 시작되지 않고 어떤 문장도 실행되지 않는다. X04의 식 `total / people`은 문법과 타입이 올바르므로 컴파일은 성공한다. 제수가 0이라는 것은 실행 중에 값이 정해져야 드러나므로, JVM이 앞의 출력문을 실행한 뒤 나눗셈 명령에 도달한 순간에 `ArithmeticException`이 발생한다. 즉 X03은 첫 단계(컴파일), X04는 마지막 단계(실행)에서 실패했다.

</details>

**Q5.** 이 플랫폼이 컴파일에 `-encoding UTF-8`, 실행에 `-Dfile.encoding=UTF-8`을 명시하는 이유를 "한 번 작성하면 어디서나 실행"의 한계와 연결해 설명하라.

<details><summary>모범 설명 보기</summary>

바이트코드의 의미는 플랫폼과 무관하지만, 소스 파일의 바이트를 문자로 읽거나 프로그램이 출력할 문자를 바이트로 바꾸는 방식은 Java 17에서 운영체제와 로캘이 정하는 기본 문자 집합을 따른다. 한국어 Windows에서는 기본값이 `MS949`이고 Linux에서는 보통 UTF-8이므로, 옵션 없이 실행하면 같은 소스와 프로그램이 환경에 따라 한글을 다르게 처리한다. 이것은 이식성이 바이트코드의 의미에만 해당하고 실행 환경까지 같게 만들지는 않는다는 한계의 예다. 플랫폼은 문자 집합을 명시해 어느 환경에서 채점하든 같은 결과가 나오게 한다.

</details>

## 관련 실습

- [J01-E01 소스 코드에서 실행까지의 단계 판별](exercise:J01-E01): `javac`, 클래스 로더, 바이트코드 검증기, 실행 엔진이 각각 무엇을 입력받아 무엇을 만드는지 고르고, 주어진 실패가 어느 단계에서 일어났는지 판별한다.

이 문제는 이 강의의 "소스에서 실행까지" 표만으로 대부분 풀 수 있지만, 클래스 로더와 검증기에 관한 문항은 [클래스 로딩과 프로그램 실행](lesson:J01-L03)을 읽은 뒤 푸는 것이 좋다. 권장 순서는 이 강의 → [javac와 바이트코드](lesson:J01-L02) → [클래스 로딩과 프로그램 실행](lesson:J01-L03) → J01-E01이다. 문항을 풀 때는 답을 고르기 전에 "이 단계의 입력은 무엇이고 산출물은 무엇인가"를 먼저 말로 적어 본다.

## 참고 자료

- [The Java Language Specification, Java SE 17 Edition](https://docs.oracle.com/javase/specs/jls/se17/html/index.html): 4.2절(정수형의 크기와 범위), 15.17.2절(정수 나눗셈과 `ArithmeticException`).
- [The Java Virtual Machine Specification, Java SE 17 Edition, Chapter 2](https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-2.html): JVM이 명세 수준에서 무엇을 정하고 무엇을 구현에 맡기는지.
- [Java SE 17 API Specification](https://docs.oracle.com/en/java/javase/17/docs/api/index.html): `System.getProperties`가 제공하는 표준 시스템 속성 목록, `Runtime.Version`.
- [JDK 17 Tool Specifications: javac](https://docs.oracle.com/en/java/javase/17/docs/specs/man/javac.html), [java](https://docs.oracle.com/en/java/javase/17/docs/specs/man/java.html), [jshell](https://docs.oracle.com/en/java/javase/17/docs/specs/man/jshell.html): 도구별 옵션(`-d`, `-encoding`, `--release` 등).
- [OpenJDK: JDK 17](https://openjdk.org/projects/jdk/17/): JDK 17 릴리스에 포함된 변경 목록.
- [OpenJDK: HotSpot Group](https://openjdk.org/groups/hotspot/): HotSpot JVM 구현에 관한 자료.
- [JEP 400: UTF-8 by Default](https://openjdk.org/jeps/400): Java 18에서 기본 문자 집합이 UTF-8로 바뀐 배경과 Java 17까지의 동작.
- [Oracle Java SE Support Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html): 배포판 제공자 한 곳의 LTS 지원 정책 예시. 다른 배포판은 각자의 일정표를 따른다.
