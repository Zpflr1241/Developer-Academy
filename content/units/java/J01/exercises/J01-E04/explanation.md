## 접근
이 문제의 핵심은 패키지 이름, 디렉터리, 명령의 세 가지가 서로 대응한다는 것이다. 플랫폼은 두 파일을 한 번에 컴파일하고 `app.Main`을 실행한다. 실제로는 다음과 같은 명령이 쓰인다.

```
javac -d out/main app/Main.java util/Receipt.java
java -cp out/main app.Main
```

`javac -d out/main`은 각 클래스를 선언된 패키지에 맞춰 `out/main/app/Main.class`, `out/main/util/Receipt.class`로 저장한다. `java -cp out/main app.Main`은 클래스패스 `out/main` 아래에서 `app/Main.class`를 찾아 실행한다. 즉 `package app;`이라는 선언이 `app.Main`이라는 이름과 `app/Main.class`라는 경로를 정한다.

## 모범 답안 해설
- `util/Receipt.java`는 `package util;`을, `app/Main.java`는 `package app;`을 첫 문장으로 가진다.
- `Main`은 `import util.Receipt;`로 다른 패키지의 클래스를 이름만으로 쓸 수 있게 한다.
- 첫 줄은 `System.out.println(Receipt.line(item, price));`, 둘째 줄은 `System.out.println("세금 포함: " + Receipt.withTax(price) + "원");`이다. 메서드는 `static`이므로 객체를 만들지 않고 `클래스이름.메서드(...)`로 호출한다.

선언이 어긋났을 때의 실제 메시지는 다음과 같다(플랫폼에서 실행한 결과).

1. **`Main`에 `package app;`이 없을 때.** 컴파일은 성공하지만 실행에서 실패한다. 시작 코드도 이 상태다.

```
Error: Could not find or load main class app.Main
Caused by: java.lang.ClassNotFoundException: app.Main
```

   `javac`는 `Main.class`를 `out/main/Main.class`에 저장하는데 `java`는 `out/main/app/Main.class`를 찾기 때문이다.

2. **`Receipt`에 `package util;`이 없을 때.** `Main`이 `import util.Receipt;`를 쓰면 컴파일 단계에서 실패한다.

```
src/app/Main.java:4: error: package util does not exist
import util.Receipt;
           ^
src/app/Main.java:11: error: cannot find symbol
        System.out.println(Receipt.line(item, price));
                           ^
  symbol:   variable Receipt
  location: class Main
...
3 errors
```

   `Receipt`는 기본 패키지(이름 없는 패키지)에 놓여 `util.Receipt`라는 이름을 가지지 않기 때문이다. 이름 없는 패키지의 클래스는 import할 수 없다.

3. **import를 빠뜨렸을 때.** 두 파일의 패키지가 맞아도 `Main`이 이름을 알려 주지 않으면 `cannot find symbol`이 난다.

```
src/app/Main.java:10: error: cannot find symbol
        System.out.println(Receipt.line(item, price));
                           ^
  symbol:   variable Receipt
  location: class Main
src/app/Main.java:11: error: cannot find symbol
        System.out.println("세금 포함: " + Receipt.withTax(price) + "원");
                                       ^
  symbol:   variable Receipt
  location: class Main
2 errors
```

   메시지가 `package util does not exist`가 아니라 `cannot find symbol`인 것에 주목한다. `Receipt` 클래스는 존재하지만 `Main`이 그 이름을 쓰는 방법을 선언하지 않았다는 뜻이다. `import util.Receipt;`를 추가하거나 `util.Receipt.line(...)`처럼 풀네임을 쓰면 해결된다.

## 복잡도와 대안
- import 대신 `util.Receipt.line(item, price)`처럼 정규화된 이름을 매번 써도 동작은 같다. 이름이 길어지면 읽기 어려우므로 보통 import를 쓴다.
- `import util.*;`도 가능하지만 어떤 클래스를 쓰는지 드러나지 않아 이 과정에서는 클래스를 명시하는 import를 권장한다.
- 이 채점기는 모든 소스 파일을 `javac -d`에 함께 넘기므로 패키지 선언이 디렉터리와 달라도 컴파일은 된다. 어긋남은 실행 때(진입점의 경우)나 import 때(다른 클래스의 경우) 드러난다. 그래서 `util` 클래스의 선언은 정적 검사로 함께 확인한다.
- `Receipt`를 부르지 않고 `Main`에서 같은 문자열을 직접 만들어도 출력은 같다. 그러나 그러면 다른 패키지의 클래스를 쓰는 연습이 빠지므로 정적 검사가 `Receipt.line(`과 `Receipt.withTax(` 호출을 확인한다.

## 배운 점
- 패키지 선언, 디렉터리 구조, 정규화된 이름(`app.Main`)은 서로 맞아야 한다.
- 다른 패키지의 클래스를 쓰려면 import하거나 정규화된 이름을 쓴다.
- static 메서드는 객체 없이 `클래스이름.메서드이름(인자)`로 호출한다.
- `javac -d`는 패키지 선언대로 `.class`를 배치하고 `java -cp`는 그 배치를 기준으로 클래스를 찾는다.
