import text.Label;
import text.Spare;   // 이름만 가져오고 코드에서는 쓰지 않는다

public class Main {
    public static void main(String[] args) {
        // import 덕분에 짧은 이름 Label로 쓸 수 있다
        System.out.println(Label.box("짧은 이름 Label"));
        // 정규화된 이름은 import와 상관없이 언제나 쓸 수 있다
        System.out.println(text.Label.box("정규화된 이름 text.Label"));
        // 플랫폼은 명령행 인자 없이 실행한다
        System.out.println("명령행 인자 개수: " + args.length);
    }
}
