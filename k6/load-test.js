
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://host.docker.internal:8000';

export const options = {
	stages: [
		{ duration: '2m', target: 10 },
		{ duration: '5m', target: 10 },
		{ duration: '2m', target: 0 },
	],
	summaryTrendStats: [
		'avg',
		'min',
		'med',
		'max',
		'p(95)',
		'p(99)',
	],
};

export default function () {
	const payload = JSON.stringify({
		title: `k6-test-vu-${__VU}-iteration-${__ITER}`,
	});

	const writeResponse = http.post(
		`${BASE_URL}/vacancies`,
		payload,
		{
			headers: {
				'Content-Type': 'application/json',
			},
			tags: {
				operation: 'write',
			},
		}
	);

	check(writeResponse, {
		'POST vacancy returns 201': (r) => r.status === 201,
	});

	for (let i = 0; i < 9; i++) {
		const readResponse = http.get(
			`${BASE_URL}/vacancies`,
			{
				tags: {
					operation: 'read',
				},
			}
		);

		check(readResponse, {
			'GET vacancies returns 200': (r) => r.status === 200,
		});
	}

	sleep(1);
}
