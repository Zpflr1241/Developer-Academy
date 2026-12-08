public class Main {
    public static void main(String[] args) {
        int a = 0;               // 증감 연산의 부수 효과로 오른쪽 피연산자의 평가 여부를 관찰한다
        int c1 = 0;
        boolean r1 = a > 0 && ++c1 > 0;   // 왼쪽이 false이면 오른쪽은 평가되지 않는다
        System.out.println(r1 + " " + c1);

        int c2 = 0;
        boolean r2 = a > 0 & ++c2 > 0;    // & 는 양쪽을 모두 평가한다
        System.out.println(r2 + " " + c2);

        int c3 = 0;
        boolean r3 = a == 0 || ++c3 > 0;  // 왼쪽이 true이면 오른쪽은 평가되지 않는다
        System.out.println(r3 + " " + c3);

        int c4 = 0;
        boolean r4 = a == 0 | ++c4 > 0;
        System.out.println(r4 + " " + c4);

        // 조건 연산자: 선택되지 않은 쪽은 평가되지 않는다
        int hit = 0;
        int big = a == 0 ? 100 : ++hit;
        System.out.println(big + " " + hit);

        int score = 73;
        String grade = score >= 90 ? "A" : score >= 70 ? "B" : "C";
        System.out.println(grade);

        // 비교와 논리 결과는 boolean 값이다
        System.out.println(3 < 5 && 5 < 4);
        System.out.println(true ^ true);
        System.out.println(!(3 == 3));
    }
}
