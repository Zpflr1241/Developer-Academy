public class Main {
    public static void main(String[] args) {
        StringBuilder sb = new StringBuilder();
        int lastCapacity = sb.capacity();
        System.out.println("초기 용량: " + lastCapacity);

        for (int i = 1; i <= 100; i++) {
            sb.append('x');
            if (sb.capacity() != lastCapacity) {     // 용량이 바뀐 순간만 출력
                lastCapacity = sb.capacity();
                System.out.println("길이 " + sb.length() + "에서 용량 " + lastCapacity);
            }
        }

        StringBuilder t = new StringBuilder("world");
        t.insert(0, "hello ").append('!');
        System.out.println(t);
        System.out.println(t.reverse());
        t.reverse().setLength(5);                    // 앞 5글자만 남긴다
        System.out.println(t.toString() + "|" + t.length());
        t.setLength(7);                              // 늘리면 '\0'으로 채운다
        System.out.println((int) t.charAt(6) + "|" + t.length());
    }
}
