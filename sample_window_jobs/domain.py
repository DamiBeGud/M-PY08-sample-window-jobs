def window_result(reference, samples, width):
    if width < 1 or width > len(samples):
        raise ValueError("invalid_window_width")
    running = sum(samples[:width])
    sums = [running]
    for index in range(width, len(samples)):
        running += samples[index] - samples[index - width]
        sums.append(running)
    return {"reference": reference, "sums": sums, "maximum": max(sums)}
