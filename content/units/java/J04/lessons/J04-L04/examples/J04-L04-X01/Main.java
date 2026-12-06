public class Main {
    public static void main(String[] args) {
        String s = "java";
        String alias = s;                 // 같은 String 객체를 가리키는 두 번째 참조

        s.toUpperCase();                  // 반환값을 버렸으므로 아무 효과가 없다
        System.out.println("버린 뒤: " + s);

        String upper = s.toUpperCase();   // 새 객체를 받아야 쓸 수 있다
        System.out.println("upper: " + upper);
        System.out.println("원본: " + s);

        s = s.concat("17");               // 변수 s가 새 객체를 가리키도록 바꾼다
        System.out.println("s: " + s);
        System.out.println("alias: " + alias);   // 옛 객체는 그대로다
        System.out.println("replace: " + alias.replace('a', 'o') + " / " + alias);
    }
}
