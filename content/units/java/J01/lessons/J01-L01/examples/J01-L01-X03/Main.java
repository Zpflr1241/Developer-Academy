// javac 단계에서 실패하는 프로그램이다.
// 컴파일이 실패하면 Main.class가 만들어지지 않으므로 JVM은 실행할 것이 없다.
public class Main {
    public static void main(String[] args) {
        System.out.println("이 줄도 출력되지 않는다");
        // println을 printn으로 잘못 썼다: 그런 이름의 메서드는 없다
        System.out.printn("철자가 틀린 출력문");
    }
}
