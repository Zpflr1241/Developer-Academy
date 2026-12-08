/**
 * 총 초를 일·시·분·초로 분해하고, 일·시·분·초를 총 초로 합치는 유틸리티.
 */
public class TimeParts {

    private static final long SECONDS_PER_MINUTE = 60;
    private static final long SECONDS_PER_HOUR = 3600;
    private static final long SECONDS_PER_DAY = 24 * 3600 * 60;

    // 총 초에 들어 있는 완전한 하루의 수
    public static int days(long totalSeconds) {
        return (int) (totalSeconds / SECONDS_PER_DAY);
    }

    // 하루를 뺀 나머지에서 완전한 시간의 수 (0~23)
    public static int hours(long totalSeconds) {
        return (int) (totalSeconds % SECONDS_PER_DAY / SECONDS_PER_HOUR);
    }

    // 시간을 뺀 나머지에서 완전한 분의 수 (0~59)
    public static int minutes(long totalSeconds) {
        return (int) (totalSeconds % SECONDS_PER_HOUR / SECONDS_PER_MINUTE);
    }

    // 분을 뺀 남은 초 (0~59)
    public static int seconds(long totalSeconds) {
        return (int) (totalSeconds % SECONDS_PER_MINUTE);
    }

    // 일·시·분·초를 총 초로 합친다. 곱셈 전에 long으로 승격해 int 범위에서 감기지 않게 한다.
    public static long toTotalSeconds(int days, int hours, int minutes, int seconds) {
        return days * SECONDS_PER_DAY + hours * SECONDS_PER_HOUR + minutes * SECONDS_PER_MINUTE + seconds;
    }
}
