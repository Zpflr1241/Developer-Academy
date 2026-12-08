public class Main {
    public static void main(String[] args) {
        int n = 5;

        int c1 = 0;
        for (int i = 0; i < n; i++) {
            c1++;
        }
        int c2 = 0;
        for (int i = 0; i <= n; i++) {
            c2++;
        }
        int c3 = 0;
        for (int i = 1; i <= n; i++) {
            c3++;
        }
        int c4 = 0;
        for (int i = 3; i < 20; i += 4) {
            c4++;
        }
        int c5 = 0;
        for (int i = 10; i > 0; i -= 3) {
            c5++;
        }

        System.out.println("i=0; i<n; i++      : " + c1);
        System.out.println("i=0; i<=n; i++     : " + c2);
        System.out.println("i=1; i<=n; i++     : " + c3);
        System.out.println("i=3; i<20; i+=4    : " + c4 + " (공식 " + ((20 - 3 + 4 - 1) / 4) + ")");
        System.out.println("i=10; i>0; i-=3    : " + c5 + " (공식 " + ((10 - 0 + 3 - 1) / 3) + ")");
    }
}
