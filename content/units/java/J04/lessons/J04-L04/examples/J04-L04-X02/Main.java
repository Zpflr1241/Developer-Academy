public class Main {
    public static void main(String[] args) {
        String a = "ab";
        String b = "ab";
        String c = "a" + "b";             // 컴파일 타임 상수식
        String half = "a";
        String d = half + "b";            // half는 상수 변수가 아니므로 실행 시점 연결
        final String fixed = "a";
        String e = fixed + "b";           // final + 상수 초기화: 상수식
        String f = new String("ab");      // 항상 새 객체

        System.out.println("a == b          : " + (a == b));
        System.out.println("a == c          : " + (a == c));
        System.out.println("a == d          : " + (a == d));
        System.out.println("a == e          : " + (a == e));
        System.out.println("a == f          : " + (a == f));
        System.out.println("a == d.intern() : " + (a == d.intern()));
        System.out.println("a.equals(d)     : " + a.equals(d));
        System.out.println("a.equals(f)     : " + a.equals(f));
    }
}
