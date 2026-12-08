public class Main {
    public static void main(String[] args) {
        int i = 5;
        int post = i++;          // 식의 값은 증가 전 값, 부수 효과로 i는 6
        System.out.println(post + " " + i);

        int j = 5;
        int pre = ++j;           // 식의 값은 증가 후 값
        System.out.println(pre + " " + j);

        // 왼쪽에서 오른쪽으로 평가한다
        int k = 1;
        int r = k++ + ++k;       // 1 + 3
        System.out.println(r + " " + k);

        int m = 3;
        m = m++ + ++m;           // 3 + 5 = 8, 마지막 대입이 증가 결과를 덮어쓴다
        System.out.println(m);

        int n = 3;
        n = n++;                 // n은 3 그대로
        System.out.println(n);

        // 피연산자는 왼쪽부터 평가된다: 먼저 x(=1)를 읽은 뒤 x = 10이 실행된다
        int x = 1;
        int sum = x + (x = 10);
        System.out.println(sum + " " + x);
    }
}
