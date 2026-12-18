
import http from 'k6/http';
import { check } from 'k6';

export const options = {
	vus: 1,
	iterations: 1,
};

export default function () {
	const response = http.get('http://app:8000/health');

	check(response, {
		'API health returns 200': (r) => r.status === 200,
	});
}
