public class Main {
    public static void main(String[] args) {
        int n = 2000;

        // += 연결: 매번 새 String이 만들어지고, 그때마다 기존 내용 전체가 복사된다.
        String s = "";
        long copied = 0;                  // 복사된 문자 수의 누계
        int objects = 0;                  // 새로 만들어진 String 객체 수
        for (int i = 0; i < n; i++) {
            String before = s;
            copied += before.length() + 1;   // 기존 길이 + 새로 붙는 1문자
            s = s + "x";
            if (s != before) {
                objects++;
            }
        }
        System.out.println("+= 길이: " + s.length());
        System.out.println("+= 새 객체 수: " + objects);
        System.out.println("+= 복사된 문자 수: " + copied);

        // StringBuilder: 같은 객체의 버퍼에 이어 붙인다. 문자당 복사는 평균 상수 번이다.
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) {
            sb.append('x');
        }
        System.out.println("sb 길이: " + sb.length());
        System.out.println("결과 동일: " + s.equals(sb.toString()));
        System.out.println("n(n+1)/2 = " + (long) n * (n + 1) / 2);
    }
}
