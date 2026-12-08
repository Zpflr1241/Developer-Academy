public class Main {
    public static void main(String[] args) {
        // var는 오른쪽 식의 타입을 그대로 가져온다. 리터럴이 다르면 타입이 달라진다.
        var i = 7;
        var l = 7L;
        var d = 7.0;
        var f = 7.0F;
        System.out.println(i / 2);
        System.out.println(l / 2);
        System.out.println(d / 2);
        System.out.println(f / 2);

        // int로 추론된 변수는 int의 범위를 따른다
        var max = 2147483647;
        System.out.println(max + 1);
        var wide = 2147483647L;
        System.out.println(wide + 1);

        // 상수는 final과 UPPER_SNAKE_CASE로 쓴다
        final int SECONDS_PER_MINUTE = 60;
        final int MINUTES_PER_HOUR = 60;
        int secondsPerHour = SECONDS_PER_MINUTE * MINUTES_PER_HOUR;
        System.out.println(secondsPerHour);
    }
}
